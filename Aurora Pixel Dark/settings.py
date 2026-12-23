"""Session UI for the Pixel pack. FreeCAD owns the global icon size."""
from pathlib import Path
import runpy

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

ROOT = Path(__file__).parent
FONTS = {"Pixelify Sans": "pixelifysans.ttf", "Jersey 10": "jersey10.ttf"}
PIE = runpy.run_path(str(ROOT / "pie_menu.py"))
PALETTE = runpy.run_path(str(ROOT / "command_palette.py"))
CONTEXT = runpy.run_path(str(ROOT / "context_toolbar.py"))
DEFAULTS = {**CONTEXT["DEFAULTS"], **PIE["DEFAULTS"], "PaletteShortcut": PALETTE["SHORTCUTS"][0],
            "Icon Size": 20, "Typography": "Inter", "Icon Palette": "Steel", "Animated": True}


class PixelSettings(QtCore.QObject):
    def __init__(self, active, refresh_icons):
        self.window = Gui.getMainWindow()
        super().__init__(self.window)
        self.active = active
        self.refresh_icons = refresh_icons
        self.general = App.ParamGet("User parameter:BaseApp/Preferences/General")
        self.prefs = App.ParamGet("User parameter:BaseApp/Preferences/AuroraPixel")
        self.menu = QtWidgets.QMenu("Aurora", self.window)
        self.menu.setObjectName("AuroraPixelMenu")
        self.items = {}
        self.dialog = None
        self.menu.addAction("Aurora Settings…").triggered.connect(self.configure)
        self.home = runpy.run_path(str(ROOT / "welcome.py"))["StartPage"](self)
        self.menu.addAction("Aurora Start").triggered.connect(self.home.open)
        self.menu.addSeparator()
        previews = runpy.run_path(str(ROOT / "previews.py"))
        self.tips = previews["Previews"](self)
        self.pie = PIE["PieMenu"](self)
        self.palette = PALETTE["Palette"](self, previews, PIE["workbenches"])
        self.context_bar = CONTEXT["ContextToolbar"](self, PALETTE)
        self.menu.addSeparator()
        for family, file in FONTS.items():
            if family not in QtGui.QFontDatabase().families():
                QtGui.QFontDatabase.addApplicationFont(str(Path(__file__).parent / "fonts" / file))
        self.fonts = QtGui.QFontDatabase().families()
        self.add_options("Icon Size", (16, 20, 24, 32))
        self.add_options("Typography", ("Inter", *FONTS))
        self.add_options("Icon Palette", ("Steel", "Original"))
        self.menu.addSeparator()
        self.menu.addAction("Restore Defaults").triggered.connect(self.reset)
        self.menu.aboutToShow.connect(self.check)
        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.sync)
        self.window.installEventFilter(self)
        self.window.workbenchActivated.connect(self.schedule)
        self.schedule()

    def configure(self):
        if self.dialog is None:
            self.dialog = SettingsDialog(self)
        self.dialog.populate({key: self.current(key) for key in DEFAULTS})
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

    def add_options(self, key, values):
        submenu = self.menu.addMenu(key)
        for value in values:
            item = submenu.addAction(f"{value} px" if key == "Icon Size" else value)
            item.setCheckable(True)
            if key == "Typography":
                item.setEnabled(value in self.fonts)
            item.triggered.connect(lambda checked=False, k=key, v=value: self.apply({k: v}))
            self.items[key, value] = item

    def current(self, key):
        if key == "Icon Size":
            return self.general.GetInt("ToolbarIconSize", self.window.iconSize().width())
        if isinstance(DEFAULTS[key], bool):
            return self.prefs.GetBool(key, DEFAULTS[key])
        if isinstance(DEFAULTS[key], int):
            return self.prefs.GetInt(key, DEFAULTS[key])
        field = key.replace(" ", "")
        return self.prefs.GetString(field, DEFAULTS[key])

    def check(self):
        for (key, value), item in self.items.items():
            checked = self.current(key) == value
            if checked != item.isChecked():
                item.setChecked(checked)

    def reset(self):
        self.apply(DEFAULTS)

    def apply(self, changes):
        if not self.active():
            self.stop()
            return
        for key, value in changes.items():
            if key == "Icon Size":
                self.general.SetInt("ToolbarIconSize", value)
                size = QtCore.QSize(value, value)
                self.window.setIconSize(size)
                # Some workbench bars have an explicit size and ignore the window signal.
                for bar in self.window.findChildren(QtWidgets.QToolBar):
                    if bar.parentWidget() == self.window and bar.iconSize() != size:
                        bar.setIconSize(size)
            elif isinstance(value, int) and not isinstance(value, bool):
                self.prefs.SetInt(key, value)
            elif isinstance(value, bool):
                self.prefs.SetBool(key, value)
                if key == "Animated" and not value:
                    self.tips.dismiss()
            else:
                self.prefs.SetString(key.replace(" ", ""), value)
        if "PaletteShortcut" in changes:
            self.palette.configure()
        if CONTEXT["DEFAULTS"].keys() & changes.keys():
            self.context_bar.configure()
        if PIE["DEFAULTS"].keys() & changes.keys():
            self.pie.configure()
        if "Icon Palette" in changes:
            self.refresh_icons()
        self.sync()

    def schedule(self, *args):
        self.timer.start(0)

    def eventFilter(self, obj, event):
        if event.type() == QtCore.QEvent.StyleChange:
            self.schedule()
        elif event.type() == QtCore.QEvent.LayoutRequest and not self.timer.isActive():
            self.dock_titles(True)
        return False

    def typography(self, family):
        if self.window.property("auroraType") == family:
            return
        self.window.setProperty("auroraType", family)
        for cls in (QtWidgets.QMenuBar, QtWidgets.QMenu, QtWidgets.QTabBar):
            for widget in self.window.findChildren(cls):
                widget.style().unpolish(widget)
                widget.style().polish(widget)
                widget.updateGeometry()
                widget.update()

    def dock_titles(self, enabled):
        # Keep dragging and the three FreeCAD controls on tabbed docks.
        for name in ("Model", "Tasks"):
            dock = self.window.findChild(QtWidgets.QDockWidget, name)
            title = dock.titleBarWidget() if dock else None
            if title is None or title.objectName() != "OverlayTitle":
                continue
            duplicate = enabled and not dock.isFloating() and bool(self.window.tabifiedDockWidgets(dock))
            if bool(title.property("auroraTabbed")) != duplicate:
                title.setProperty("auroraTabbed", duplicate)
                title.style().unpolish(title)
                title.style().polish(title)
                title.update()

    def sync(self):
        if not self.active():
            self.stop()
            return
        strip = self.window.menuBar()
        if self.menu.menuAction() not in strip.actions():
            strip.addMenu(self.menu)
        family = self.current("Typography")
        self.typography(family if family in self.fonts else "Inter")
        self.dock_titles(True)
        self.pie.sync_tabs()
        self.palette.configure()
        self.check()

    def stop(self):
        self.timer.stop()
        self.context_bar.stop()
        self.palette.stop()
        self.pie.stop()
        self.tips.stop()
        self.home.stop()
        if self.dialog is not None:
            self.dialog.close()
            self.dialog.deleteLater()
        self.window.removeEventFilter(self)
        self.window.workbenchActivated.disconnect(self.schedule)
        self.window.menuBar().removeAction(self.menu.menuAction())
        self.dock_titles(False)
        self.typography(None)
        self.menu.deleteLater()
        self.deleteLater()
        if getattr(Gui, "_aurora_pixel", None) is self:
            Gui._aurora_pixel = None
class SettingsDialog(QtWidgets.QDialog):
    """Stage changes locally until Apply. Native size is left alone if unchanged."""

    def __init__(self, owner):
        super().__init__(owner.window)
        self.owner = owner
        self.steel = runpy.run_path(str(ROOT / "steel.py"))["icon_for"]
        self.setObjectName("AuroraSettings")
        self.setWindowTitle("Aurora Settings")
        self.setMinimumWidth(452)
        self.setWindowModality(QtCore.Qt.WindowModal)
        outer = QtWidgets.QVBoxLayout(self)
        outer.setContentsMargins(14, 14, 14, 14)
        tabs = QtWidgets.QTabWidget()
        outer.addWidget(tabs)
        appearance = QtWidgets.QWidget()
        self.pie = PIE["PieOptions"]()
        tabs.addTab(appearance, "Appearance")
        tabs.addTab(self.pie, "Pie Menu")
        self.context_bar = CONTEXT["Options"]()
        tabs.addTab(self.context_bar, "Contextual Toolbar")
        layout = QtWidgets.QVBoxLayout(appearance)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(16)
        form = QtWidgets.QFormLayout()
        form.setSpacing(14)
        layout.addLayout(form)
        self.sizes = QtWidgets.QButtonGroup(self)
        sizes = QtWidgets.QHBoxLayout()
        sizes.setSpacing(2)
        for value in (16, 20, 24, 32):
            button = QtWidgets.QPushButton(f"{value} px")
            button.setCheckable(True)
            button.setAutoDefault(False)
            self.sizes.addButton(button, value)
            button.clicked.connect(self.preview)
            sizes.addWidget(button)
        form.addRow("Icon size", sizes)
        self.typeface = QtWidgets.QComboBox()
        self.typeface.addItems([key for key in ("Inter", *FONTS) if key in owner.fonts])
        form.addRow("Typography", self.typeface)
        self.typeface.currentTextChanged.connect(self.preview)
        self.steel_button = QtWidgets.QRadioButton("Steel")
        self.original = QtWidgets.QRadioButton("Original")
        radios = QtWidgets.QHBoxLayout()
        for radio in (self.steel_button, self.original):
            radios.addWidget(radio)
            radio.clicked.connect(self.preview)
        form.addRow("Icon palette", radios)
        self.animated = QtWidgets.QCheckBox("Animated tooltips")
        self.animated.setToolTip("Show animated examples and command hints on FreeCAD toolbars.")
        form.addRow("", self.animated)
        self.shortcut = QtWidgets.QComboBox()
        self.shortcut.addItems(PALETTE["SHORTCUTS"])
        form.addRow("Command Palette", self.shortcut)
        self.caption = QtWidgets.QLabel("Preview   ·   Part Design")
        layout.addWidget(self.caption)
        self.sample = []
        strip = QtWidgets.QHBoxLayout()
        for name in ("AdditiveBox", "Pad", "Fillet", "AdditivePipe", "Pocket"):
            label = QtWidgets.QLabel()
            label.setObjectName("AuroraSample")
            label.setAlignment(QtCore.Qt.AlignCenter)
            label.setFixedHeight(52)
            strip.addWidget(label)
            self.sample.append((label, ROOT / "icons/AuroraPixelDark/scalable" / ("PartDesign_" + name + ".svg")))
        layout.addLayout(strip)
        buttons = QtWidgets.QHBoxLayout()
        defaults = QtWidgets.QPushButton("Restore defaults")
        defaults.clicked.connect(lambda: self.populate(DEFAULTS))
        buttons.addWidget(defaults)
        buttons.addStretch()
        cancel = QtWidgets.QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        apply = QtWidgets.QPushButton("Apply")
        apply.setDefault(True)
        apply.clicked.connect(self.commit)
        buttons.addWidget(apply)
        outer.addLayout(buttons)

    def populate(self, values):
        self.context_bar.populate(values)
        self.pie.populate(values)
        self.shortcut.setCurrentText(values["PaletteShortcut"])
        size = values["Icon Size"]
        if self.sizes.button(size) is None:
            self.sizes.setExclusive(False)
            for button in self.sizes.buttons():
                button.setChecked(False)
            self.sizes.setExclusive(True)
        else:
            self.sizes.button(size).setChecked(True)
        self.typeface.setCurrentText(values["Typography"])
        (self.steel_button if values["Icon Palette"] == "Steel" else self.original).setChecked(True)
        self.animated.setChecked(values["Animated"])
        self.preview()

    def preview(self, *args):
        family = self.typeface.currentText()
        px = {"Pixelify Sans": 17, "Jersey 10": 18}.get(family, 13)
        self.caption.setStyleSheet(f'font-family: "{family}"; font-size: {px}px;')
        size = self.sizes.checkedId()
        if size < 0:
            size = min(48, self.owner.current("Icon Size"))
        for label, path in self.sample:
            icon = self.steel(path) if self.steel_button.isChecked() else QtGui.QIcon(str(path))
            label.setPixmap(icon.pixmap(size, size))

    def commit(self):
        pie = self.pie.values()
        if pie is None:
            return
        shortcut = self.shortcut.currentText()
        if shortcut != self.owner.current("PaletteShortcut") and PALETTE["conflict"](shortcut):
            QtWidgets.QMessageBox.warning(self, "Command Palette", "This shortcut is already in use.")
            return
        context = self.context_bar.values()
        key = context["ContextShortcut"]
        if key != self.owner.current("ContextShortcut") and PALETTE["conflict"](key):
            QtWidgets.QMessageBox.warning(self, "Contextual Toolbar", "This shortcut is already in use.")
            return
        changes = {**pie, **context, "PaletteShortcut": shortcut, "Typography": self.typeface.currentText(),
                   "Icon Palette": "Steel" if self.steel_button.isChecked() else "Original",
                   "Animated": self.animated.isChecked()}
        if self.sizes.checkedId() > 0:
            changes["Icon Size"] = self.sizes.checkedId()
        self.owner.apply({k: v for k, v in changes.items() if v != self.owner.current(k)})
        self.accept()
