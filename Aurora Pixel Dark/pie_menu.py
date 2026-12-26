"""Hold a shortcut in the 3D view to switch workbenches or run a command."""
from math import atan2, cos, hypot, pi, sin
from PySide import QtCore as C, QtGui as G, QtWidgets as W
import FreeCAD as App
import FreeCADGui as Gui

Qt = C.Qt
EVENT = C.QEvent
KEYS = {"Tab": Qt.Key_Tab, "F6": Qt.Key_F6, "F7": Qt.Key_F7, "F8": Qt.Key_F8}
SMART_KEYS = ("Ctrl+Space", "Shift+Space", "Shift+Tab", "Ctrl+Alt+Space", "Disabled")
PREFERRED = ("PartDesign", "Part", "Surface", "Assembly", "SurfaceOffset",
             "Curves", "Draft", "Sketcher", "TechDraw", "Spreadsheet", "Mesh")
DEFAULTS = {"SmartShortcut": SMART_KEYS[0], "PieEnabled": True, "PieShortcut": "Tab", "PieRadius": 140,
            "PieIconSize": 32, "PieAnimation": True, "PieHideTabs": False,
            "PieFavorites": ""}


def workbenches():
    # The native activation actions already carry localized titles and Aurora icons.
    available = Gui.listWorkbenches()
    command = Gui.Command.get("Std_Workbench")
    result = {}
    for action in command.getAction() if command else ():
        name = action.objectName()
        if name in available and name != "NoneWorkbench":
            result[name] = (action.text().replace("&", ""), action.icon(), action.isEnabled())
    return result


def favorites(saved, items):
    preferred = [base + "Workbench" for base in PREFERRED]
    names = saved.split(",") if saved else preferred
    valid = list(dict.fromkeys(key for key in names if key in items))
    if not saved or not valid:
        valid = list(dict.fromkeys(valid + [k for k in preferred if k in items] + list(items)))
    return valid[:8]


class PieOptions(W.QWidget):
    """Stage preferences until the parent dialog is accepted."""

    def __init__(self):
        super().__init__()
        form = W.QFormLayout(self)
        form.setSpacing(9)
        self.enabled = W.QCheckBox("Enable workbench pie menu")
        form.addRow(self.enabled)
        self.shortcut = W.QComboBox()
        self.shortcut.addItems(list(KEYS))
        form.addRow("Workbenches", self.shortcut)
        self.smart = W.QComboBox()
        self.smart.addItems(SMART_KEYS)
        self.smart.setToolTip("Press once in the 3D view, then click a tool. Esc or click outside to cancel.")
        form.addRow("Smart Pie Menu", self.smart)
        sizes = W.QHBoxLayout()
        self.radius = W.QSpinBox()
        self.radius.setRange(110, 210)
        self.radius.setSingleStep(10)
        self.radius.setSuffix(" px")
        sizes.addWidget(self.radius)
        sizes.addWidget(W.QLabel("Icon size"))
        self.icons = W.QComboBox()
        for size in (24, 32, 40):
            self.icons.addItem(f"{size} px", size)
        sizes.addWidget(self.icons)
        form.addRow("Radius", sizes)
        flags = W.QHBoxLayout()
        self.motion = W.QCheckBox("Animate opening")
        self.hide = W.QCheckBox("Hide workbench tabs")
        flags.addWidget(self.motion)
        flags.addWidget(self.hide)
        form.addRow(flags)
        form.addRow(W.QLabel("Favorites   ·   Clockwise from the top"))
        grid = W.QGridLayout()
        self.slots = []
        for i in range(8):
            combo = W.QComboBox()
            combo.setSizeAdjustPolicy(W.QComboBox.AdjustToMinimumContentsLengthWithIcon)
            combo.setMinimumContentsLength(12)
            grid.addWidget(W.QLabel(str(i+1)), i%4, 2*(i//4))
            grid.addWidget(combo, i%4, 2*(i//4)+1)
            self.slots.append(combo)
        form.addRow(grid)
        tip = W.QLabel("Workbenches: hold and release. Smart Pie: press once, then click a tool. Press Esc or click outside to cancel.")
        tip.setWordWrap(True)
        form.addRow(tip)

    def populate(self, values):
        self.enabled.setChecked(values["PieEnabled"])
        self.smart.setCurrentText(values["SmartShortcut"])
        shortcut = values["PieShortcut"]
        self.shortcut.setCurrentText(shortcut if shortcut in KEYS else "Tab")
        self.radius.setValue(values["PieRadius"])
        index = self.icons.findData(values["PieIconSize"])
        self.icons.setCurrentIndex(index if index >= 0 else 1)
        self.motion.setChecked(values["PieAnimation"])
        self.hide.setChecked(values["PieHideTabs"])
        items = workbenches()
        self.initial = favorites(values["PieFavorites"], items)
        self.saved = values["PieFavorites"]
        for i, combo in enumerate(self.slots):
            combo.clear()
            combo.addItem("—", "")
            for name, (label, icon, _) in items.items():
                combo.addItem(icon, label, name)
            if i < len(self.initial):
                combo.setCurrentIndex(combo.findData(self.initial[i]))

    def values(self):
        names = [box.currentData() for box in self.slots if box.currentData()]
        if not names or len(set(names)) != len(names):
            W.QMessageBox.warning(self, "Pie Menu", "Choose at least one workbench and remove duplicate entries.")
            return None
        return {"SmartShortcut": self.smart.currentText(), "PieEnabled": self.enabled.isChecked(), "PieShortcut": self.shortcut.currentText(),
                "PieRadius": self.radius.value(), "PieIconSize": self.icons.currentData(),
                "PieAnimation": self.motion.isChecked(), "PieHideTabs": self.hide.isChecked(),
                "PieFavorites": self.saved if names == self.initial else ",".join(names)}


class Wheel(W.QWidget):
    """A non-focusable child overlay. No popup window or cursor warping."""

    def __init__(self, window, items, active, pos, radius, size, animate, colors):
        super().__init__(window)
        self.setObjectName("AuroraWheel")
        self.setAttribute(Qt.WA_TransparentForMouseEvents, active is not None)
        self.setMouseTracking(active is None)
        self.pressed = -1
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setFocusPolicy(Qt.NoFocus)
        self.items = items
        self.active = active
        self.selected = -1
        self.radius = min(radius, min(window.width(), window.height())//2-5)
        self.size_px = min(size, self.radius//3)
        self.dead = int(self.radius*.43)
        self.colors = colors
        self.animate = animate
        self.clock = C.QElapsedTimer()
        self.clock.start()
        r = self.radius+4
        self.setFixedSize(r*2, r*2)
        self.mid = C.QPoint(r, r)
        local = window.mapFromGlobal(pos)
        self.move(max(0, min(window.width()-2*r, local.x()-r)),
                  max(0, min(window.height()-2*r, local.y()-r)))
        self.origin = pos
        self.last = pos
        self.show()
        self.raise_()

    def point(self, pos):
        self.last = pos
        delta = self.mapFromGlobal(pos) - self.mid
        count = len(self.items)
        index = -1
        distance = hypot(delta.x(), delta.y())
        in_range = self.active is not None or distance <= self.radius
        if in_range and distance > self.dead and (self.active is None or (pos-self.origin).manhattanLength() > 5):
            angle = atan2(delta.x(), -delta.y())
            index = int((angle/(2*pi)*count + .5) % count)
        if index != self.selected:
            self.selected = index
            self.update()

    def paintEvent(self, event):
        painter = G.QPainter(self)
        try:
            painter.translate(self.mid)
            painter.setRenderHint(G.QPainter.Antialiasing)
            if self.animate:
                progress = min(1, self.clock.elapsed()/125)
                scale = 1-.16*(1-progress)**3
                painter.scale(scale, scale)
                painter.setOpacity(.55+.45*progress)
            r = self.radius
            step = 360/len(self.items)
            accent, shade = self.colors
            font = painter.font()
            font.setPixelSize(13)
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(G.QPen(G.QColor("#111519"), 3))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(C.QPoint(), r, r)
            for i, (key, title, icon, enabled) in enumerate(self.items):
                hot = i == self.selected and enabled
                a = i*step
                start = 90-a-step/2
                path = G.QPainterPath()
                path.moveTo(0,0)
                path.arcTo(C.QRectF(-r+2,-r+2,2*r-4,2*r-4),start,step)
                path.closeSubpath()
                painter.setPen(G.QPen(G.QColor("#181c20"), 2))
                fill = G.QColor(shade if hot else "#30363c" if enabled else "#24282b")
                fill.setAlpha(246 if hot else 232)
                painter.setBrush(fill)
                painter.drawPath(path)
                painter.setPen(G.QPen(G.QColor(accent if hot else "#66717b"), 2))
                painter.drawArc(-r+2,-r+2,2*r-4,2*r-4,round((start+1)*16),round((step-2)*16))
                x, y = sin(a*pi/180), -cos(a*pi/180)
                center = C.QPoint(round(x*r*.72),round(y*r*.72))
                n = self.size_px
                tile = C.QRect(0,0,n,n)
                tile.moveCenter(center)
                if icon.isNull():
                    painter.setPen(G.QColor(accent))
                    painter.drawText(tile,Qt.AlignCenter,title[:2])
                else:
                    icon.paint(painter,tile,Qt.AlignCenter,G.QIcon.Normal if enabled else G.QIcon.Disabled)
                if key == self.active:
                    painter.fillRect(round(x*(r-11))-3,round(y*(r-11))-3,7,7,G.QColor(accent))
            h = self.dead
            painter.setBrush(G.QColor("#1d2126"))
            painter.setPen(G.QPen(G.QColor("#627078"), 2))
            painter.drawEllipse(C.QPoint(),h,h)
            chosen = self.items[self.selected] if self.selected >= 0 else None
            title = chosen[1] if chosen else ("Tools" if self.active is None else "Aurora")
            action = "Click to run" if self.active is None else "Switch"
            hint = (action if chosen[3] else "Unavailable") if chosen else "Cancel"
            if chosen and chosen[0] == self.active:
                hint = "Active"
            painter.setPen(G.QColor(accent))
            painter.drawText(C.QRect(-h+6,-33,2*h-12,44),Qt.AlignCenter | Qt.TextWordWrap,
                             painter.fontMetrics().elidedText(title,Qt.ElideRight,2*h-12)
                             if " " not in title else title)
            font.setPixelSize(11)
            font.setBold(False)
            painter.setFont(font)
            painter.setPen(G.QColor("#c0cbd2"))
            painter.drawText(C.QRect(-h,12,2*h,18),Qt.AlignCenter,hint)
        finally:
            painter.end()


class PieMenu(C.QObject):
    def __init__(self, owner, smart, context, palette):
        super().__init__(owner)
        self.owner = owner
        self.smart = smart
        self.modules = (context, palette)
        self.commands = None
        self.window = owner.window
        self.app = W.QApplication.instance()
        self.area = self.window.findChild(W.QMdiArea)
        self.wheel = None
        self.hidden = None
        self.running = True
        self.timer = C.QTimer(self)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self.tick)
        self.app.installEventFilter(self)
        self.configure()

    def configure(self):
        self.cancel()
        self.options = {k: self.owner.current(k) for k in DEFAULTS}
        self.options["PieRadius"] = max(110, min(210, self.options["PieRadius"]))
        if self.options["PieIconSize"] not in (24, 32, 40):
            self.options["PieIconSize"] = 32
        self.key = KEYS.get(self.options["PieShortcut"], Qt.Key_Tab)
        self.sync_tabs()

    def sync_tabs(self):
        # Collapse only the dedicated horizontal tab strip. Do not save a
        # hidden toolbar in FreeCAD's layout or touch the combo selector.
        hide = self.options["PieEnabled"] and self.options["PieHideTabs"]
        bar = self.window.findChild(W.QToolBar, "Workbench")
        if not bar:
            return
        tabs = bar.findChild(W.QWidget, "WbTabBar")
        if hide and tabs and bar.orientation() == Qt.Horizontal and self.running:
            if self.hidden is None and not bar.isHidden() and not tabs.isHidden():
                self.hidden = (bar.minimumHeight(), bar.maximumHeight())
                bar.setFixedHeight(0)
        elif self.hidden is not None:
            low, high = self.hidden
            self.hidden = None
            bar.setMaximumHeight(high)
            bar.setMinimumHeight(low)

    def context(self, allow_tree=False, tools=False, right_click=False):
        if (not self.area or not self.owner.active() or self.app.activeModalWidget()
                or self.app.activePopupWidget() or (self.app.mouseButtons() != Qt.NoButton
                and not (right_click and self.app.mouseButtons() == Qt.RightButton))):
            return None
        sub = self.area.activeSubWindow()
        if not sub or not sub.widget() or not sub.widget().inherits("Gui::View3DInventor"):
            return None
        view = sub.widget()
        focus = self.app.focusWidget()
        tree = allow_tree and focus and focus.inherits("Gui::TreeWidget")
        if not tree and focus not in (sub, view) and not (focus and view.isAncestorOf(focus) and
                (focus.inherits("Gui::View3DInventorViewer") or focus.inherits("QOpenGLWidget")
                 or isinstance(focus, W.QGraphicsView))):
            return None
        doc = Gui.activeDocument()
        if not doc or getattr(App, "activeDraftCommand", None):
            return None
        if (doc.getInEdit() or Gui.Control.activeDialog()) and not (tools and self.smart["editing_sketch"]()):
            return None
        return view

    def begin(self, tools=False):
        view = self.context(tools=tools)
        if not view or min(self.window.width(), self.window.height()) < 220:
            return False
        pos = G.QCursor.pos()
        target = self.app.widgetAt(pos)
        if not target or (target != view and not view.isAncestorOf(target)):
            return False
        if tools:
            commands = self.smart["Commands"](self.owner, *self.modules)
            choices = commands.build()
            if not choices:
                return False
            active = None
            self.commands = commands
        else:
            items = workbenches()
            choices = [(k, *items[k]) for k in favorites(self.options["PieFavorites"], items)]
            if not choices:
                return False
            active = Gui.activeWorkbench().name()
        self.owner.context_bar.dismiss()
        self.owner.tips.dismiss()
        W.QToolTip.hideText()
        self.view = view
        self.wheel = Wheel(self.window, choices, active, pos, self.options["PieRadius"],
                           self.options["PieIconSize"], self.options["PieAnimation"], self.owner.accent_colors())
        self.timer.start()
        return True

    def tick(self):
        wheel = self.wheel
        if not wheel:
            return
        pos = G.QCursor.pos()
        if pos != wheel.last:
            wheel.point(pos)
        if wheel.animate:
            wheel.animate = wheel.clock.elapsed() < 125
            wheel.update()

    def cancel(self):
        self.timer.stop()
        self.commands = None
        if self.wheel is not None:
            self.wheel.hide()
            self.wheel.deleteLater()
            self.wheel = None
            self.view = None

    def finish(self, pos=None):
        wheel = self.wheel
        wheel.point(G.QCursor.pos() if pos is None else pos)
        choice = wheel.items[wheel.selected] if wheel.selected >= 0 else None
        view, commands = self.view, self.commands
        self.cancel()
        if not choice or not choice[3] or choice[0] == wheel.active:
            return

        def dispatch():
            try:
                if not self.running or self.context(tools=commands is not None) != view:
                    return
                if commands:
                    commands.run(choice[0])
                    return
                item = workbenches().get(choice[0])
                if item and item[2]:
                    Gui.activateWorkbench(choice[0])
            except Exception as exc:
                App.Console.PrintError(f"Aurora Pie Menu: {exc}\n")

        C.QTimer.singleShot(0, dispatch)

    def smart_key(self, event):
        shortcut = self.options["SmartShortcut"]
        if shortcut == "Shift+Tab":
            match = (event.key() in (Qt.Key_Tab, Qt.Key_Backtab)
                     and event.modifiers() == Qt.ShiftModifier)
        elif shortcut == "Shift+Space":
            match = event.key() == Qt.Key_Space and event.modifiers() == Qt.ShiftModifier
        elif shortcut == "Ctrl+Space":
            match = event.key() == Qt.Key_Space and event.modifiers() == Qt.ControlModifier
        elif shortcut == "Ctrl+Alt+Space":
            match = event.key() == Qt.Key_Space and event.modifiers() == (Qt.ControlModifier | Qt.AltModifier)
        else:
            return False
        if not match:
            return False
        lookup = getattr(Gui.Command, "listByShortcut", None)
        if lookup and lookup(shortcut):
            return False
        seq = G.QKeySequence(shortcut)
        # Qt routes active QShortcuts before KeyPress. Hidden editors can own
        # Ctrl+Space without claiming that key in the 3D viewer.
        return not any(a.isEnabled() and seq in a.shortcuts()
                       for a in self.window.findChildren(G.QAction))

    def eventFilter(self, obj, event):
        kind = event.type()
        if self.wheel is None:
            if kind != EVENT.KeyPress or event.isAutoRepeat() or obj != self.app.focusWidget():
                return False
            try:
                tools = self.smart_key(event)
                if not tools and (not self.options["PieEnabled"] or event.key() != self.key
                                  or event.modifiers() != Qt.NoModifier):
                    return False
                return self.begin(tools)
            except Exception as exc:
                self.cancel()
                App.Console.PrintWarning(f"Aurora Pie Menu: {exc}\n")
                return False
        if self.commands:
            wheel = self.wheel
            if kind in (EVENT.MouseButtonPress, EVENT.MouseButtonRelease) and isinstance(obj, W.QWidget):
                pos = event.globalPos()
                wheel.point(pos)
                if kind == EVENT.MouseButtonPress:
                    if event.button() != Qt.LeftButton or wheel.selected < 0:
                        self.cancel()
                    else:
                        wheel.pressed = wheel.selected
                elif event.button() == Qt.LeftButton and wheel.pressed >= 0:
                    if wheel.pressed == wheel.selected and wheel.items[wheel.selected][3]:
                        self.finish(pos)
                    else:
                        wheel.pressed = -1
                return True
            if kind == EVENT.MouseButtonPress:
                return False  # Wait for the QWidget event after the native window event.
            if kind == EVENT.KeyRelease:
                return event.key() in (Qt.Key_Tab, Qt.Key_Backtab, Qt.Key_Space)
            if kind == EVENT.KeyPress:
                if event.key() in (Qt.Key_Shift, Qt.Key_Control, Qt.Key_Alt):
                    return False
                if event.isAutoRepeat():
                    return True
                self.cancel()
                return True
        if kind in (EVENT.KeyPress, EVENT.KeyRelease):
            if event.key() == self.key:
                if kind == EVENT.KeyRelease and not event.isAutoRepeat():
                    self.finish()
                return True
            self.cancel()
            return event.key() == Qt.Key_Escape
        if kind in (EVENT.ApplicationDeactivate, EVENT.MouseButtonPress, EVENT.Wheel, EVENT.FocusOut) or (
                obj == self.window and kind in (EVENT.WindowDeactivate, EVENT.Resize, EVENT.Close)) or (
                obj == self.view and kind == EVENT.Hide):
            self.cancel()
        return kind == EVENT.ToolTip

    def stop(self):
        self.running = False
        self.app.removeEventFilter(self)
        self.cancel()
        self.sync_tabs()
