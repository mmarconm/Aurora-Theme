"""Reversible presentation of native FreeCAD commands. No layout preferences changed."""
import runpy
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

ROOT = Path(__file__).parent
GROUPS = runpy.run_path(str(ROOT / "groups.py"))["GROUPS"]
SIZES = {"Compact": 20, "Standard": 24, "Comfort": 32}
Qt = QtCore.Qt


def sections(bar, rules):
    starts = {key: (label, pins.split()) for key, label, pins in rules}
    label, pins = starts[""]
    items = []
    for action in bar.actions():
        key = action.objectName()
        if key and key in starts:
            yield label, pins, items
            label, pins = starts[key]
            items = []
        widget = bar.widgetForAction(action)
        if action.isSeparator() or isinstance(widget, QtWidgets.QToolButton):
            items.append((action, widget))
    yield label, pins, items


def add_command(menu, action, button):
    # A split button can own its menu independently of its QAction.
    source = button.menu()
    if source is None or source is action.menu() or not source.actions():
        menu.addAction(action)
        return
    nested = menu.addMenu(action.icon(), action.text())
    for child in source.actions():
        nested.addAction(child)


class ModernToolbar(QtCore.QObject):
    def __init__(self, active):
        self.window = Gui.getMainWindow()
        super().__init__(self.window)
        self.active = active
        self.prefs = App.ParamGet("User parameter:BaseApp/Preferences/AuroraModern")
        self.mode = self.prefs.GetString("Density", "Auto")
        self.undo = []
        self.menu = QtWidgets.QMenu("Aurora", self.window)
        self.menu.setObjectName("AuroraModernMenu")
        self.options = {}
        for name in ("Auto", *SIZES, "Native"):
            label = f"{name}  ·  {SIZES[name]} px" if name in SIZES else name
            item = self.menu.addAction(label)
            item.setCheckable(True)
            item.triggered.connect(lambda checked=False, key=name: self.choose(key))
            self.options[name] = item
        if self.mode not in self.options:
            self.mode = "Auto"
        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.refresh)
        self.window.installEventFilter(self)
        self.window.workbenchActivated.connect(self.schedule)
        self.schedule()

    def choose(self, name):
        self.mode = name
        self.prefs.SetString("Density", name)
        self.schedule()

    def schedule(self, *args):
        self.timer.start(0)

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == QtCore.QEvent.Close:
            self.timer.stop()
            self.restore()
            self.timer.start(250)  # The user may cancel closing.
        elif kind == QtCore.QEvent.Resize and self.mode == "Auto":
            self.timer.start(140)
        elif kind == QtCore.QEvent.StyleChange:
            self.timer.start(100)
        return False

    def restore(self):
        while self.undo:
            fn, args = self.undo.pop()
            try:
                fn(*args)
            except RuntimeError:
                pass  # FreeCAD can rebuild a bar on workbench activation.

    def stop(self):
        self.timer.stop()
        self.window.removeEventFilter(self)
        self.window.workbenchActivated.disconnect(self.schedule)
        self.restore()
        self.window.menuBar().removeAction(self.menu.menuAction())
        self.menu.deleteLater()
        self.deleteLater()
        if getattr(Gui, "_aurora_modern", None) is self:
            Gui._aurora_modern = None

    def refresh(self):
        if not self.active():
            self.stop()
            return
        self.restore()
        strip = self.window.menuBar()
        if self.menu.menuAction() not in strip.actions():
            strip.addMenu(self.menu)
        for key, item in self.options.items():
            item.setChecked(self.mode == key)
        wb = Gui.activeWorkbench()
        if not wb or self.mode == "Native":
            return
        name = wb.name()
        width = self.window.width()
        size = SIZES.get(self.mode)
        if not size:
            size = 20 if width < 1250 or name in ("SketcherWorkbench", "DraftWorkbench") else 24
            if name == "SurfaceOffsetWorkbench" and width >= 1300:
                size = 32
        try:
            managed = []
            for bar in self.window.findChildren(QtWidgets.QToolBar):
                rules = GROUPS.get(name, {}).get(bar.objectName())
                if rules is None or bar.isFloating() or bar.orientation() != Qt.Horizontal:
                    continue
                managed.append(bar)
                self.undo.append((bar.setIconSize, (bar.iconSize(),)))
                bar.setIconSize(QtCore.QSize(size, size))
                if not rules:
                    self.undo.append((bar.setToolButtonStyle, (bar.toolButtonStyle(),)))
                    style = Qt.ToolButtonIconOnly
                    if size == 32:
                        style = Qt.ToolButtonTextBesideIcon if self.mode == "Auto" else Qt.ToolButtonTextUnderIcon
                    bar.setToolButtonStyle(style)
                    continue
                for label, pins, items in list(sections(bar, rules)):
                    self.group(bar, label, pins, items, size, width)
            self.join_rows(managed)
        except Exception as exc:
            self.restore()
            App.Console.PrintWarning(f"Aurora Modern restored native tools: {exc}\n")

    def join_rows(self, managed):
        # Merge only adjacent modeling rows that fit. Preserve the first break
        # after the global controls and any rows with unrelated custom bars.
        # Apply restored breaks before measuring, even on consecutive mode changes.
        self.window.layout().activate()
        rows = {}
        for bar in self.window.findChildren(QtWidgets.QToolBar):
            if bar.isVisible() and self.window.toolBarArea(bar) == Qt.TopToolBarArea:
                rows.setdefault(bar.y(), []).append(bar)
        used = 0
        for y in sorted(rows):
            row = sorted(rows[y], key=lambda b: b.x())
            if any(b not in managed and b.objectName() != "Draft tray" for b in row):
                used = 0
                continue
            needed = sum(b.sizeHint().width() for b in row)
            if used and used + needed + 20 <= self.window.width() and self.window.toolBarBreak(row[0]):
                self.window.removeToolBarBreak(row[0])
                self.undo.append((self.window.insertToolBarBreak, (row[0],)))
                used += needed
            else:
                used = needed

    def group(self, bar, label, pins, items, size, width):
        commands = [(a, b) for a, b in items if not a.isSeparator()]
        if len(commands) < 2:
            return
        if self.mode == "Auto" and width < 1250:
            pins = pins[:1] if width >= 950 else []
        menu = QtWidgets.QMenu(label, bar)
        self.undo.append((menu.deleteLater, ()))
        menu.setIcon(QtGui.QIcon(str(ROOT / "icons" / (label.lower() + ".svg"))))
        menu.setToolTipsVisible(True)
        menu.setSeparatorsCollapsible(True)
        for action, button in items:
            if action.isSeparator():
                menu.addSeparator()
            else:
                add_command(menu, action, button)
                if action.objectName() in pins:
                    continue
            # Keep shared actions visible in menus and shortcuts active.
            if button is not None:
                self.undo.append((button.setMaximumSize, (button.maximumSize(),)))
                button.setMaximumSize(0, 0)
        entry = menu.menuAction()
        entry.setObjectName("AuroraGroup_" + label)
        entry.setToolTip(label + " tools")
        bar.insertAction(commands[0][0], entry)
        self.undo.append((bar.removeAction, (entry,)))
        button = bar.widgetForAction(entry)
        button.setPopupMode(QtWidgets.QToolButton.InstantPopup)
        button.setObjectName("AuroraGroup")
        style = Qt.ToolButtonTextUnderIcon if size == 32 else Qt.ToolButtonTextBesideIcon
        icons_only = size == 20 and (self.mode == "Compact" or width < 1400)
        button.setToolButtonStyle(Qt.ToolButtonIconOnly if icons_only else style)
