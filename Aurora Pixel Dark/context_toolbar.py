"""Selection-aware shortcuts for Aurora Pixel Dark. Never change the selection."""
import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore as C, QtGui as G, QtWidgets as W

Qt = C.Qt
E = C.QEvent
MODES = ("Manual", "Automatic", "Disabled")
KEYS = {"Shift+Q": Qt.ShiftModifier, "Ctrl+Alt+Q": Qt.ControlModifier | Qt.AltModifier}
DEFAULTS = {"ContextMode": MODES[0], "ContextShortcut": "Shift+Q"}
CAPTIONS = {
    "PartDesign_NewSketch": "Sketch", "Sketcher_NewSketch": "Sketch",
    "Part_RuledSurface": "Ruled", "Part_Offset": "3D Offset", "Part_XOR": "XOR",
    "Part_MakeSolid": "Solid", "PartDesign_Revolution": "Revolve",
    "SurfaceOffset_Offset": "Offset", "SurfaceOffset_Normals": "Normals",
    "SurfaceOffset_MakeSolid": "Solid", "SurfaceOffset_Stitch": "Stitch",
    "SurfaceOffset_ExtendToOpen": "Extend",
}


def signature():
    doc = App.ActiveDocument
    if not doc:
        return ()
    # Keep the order of the operands for Boolean cuts.
    return tuple((r.DocumentName, r.ObjectName, tuple(r.SubElementNames))
                 for r in Gui.Selection.getSelectionEx(doc.Name, 0))


def suggestions(active, benches):
    import Part

    shapes = []
    rows = Gui.Selection.getSelectionEx()
    for row in rows:
        if row.SubObjects:
            shapes.extend(row.SubObjects)
        elif row.Object.isDerivedFrom("Sketcher::SketchObject"):
            if len(rows) == 1:
                revolve = "PartDesign_Revolution" if active == "PartDesignWorkbench" else "Part_Revolve"
                return "Sketch", f"PartDesign_Pad PartDesign_Pocket {revolve} Part_Extrude"
            shapes.append(row.Object.Shape)
        elif hasattr(row.Object, "Shape"):
            shapes.append(row.Object.Shape)
        else:
            return "", ""
    if not shapes or any(s.isNull() for s in shapes):
        return "", ""
    source = getattr(rows[0].Object, "Shape", None)
    count = len(shapes)
    kinds = {s.ShapeType for s in shapes}
    design = active == "PartDesignWorkbench"
    # Prefer the tools of the active workbench when the inputs are equivalent.
    offset = "SurfaceOffset_Offset" if "SurfaceOffsetWorkbench" in benches else "Part_Offset"
    if kinds == {"Edge"}:
        tools = []
        if len(rows) == 1 and rows[0].SubObjects and source and source.Solids:
            prefix = "PartDesign_" if design and rows[0].Object.isDerivedFrom("PartDesign::Feature") else "Part_"
            tools.extend((prefix+"Fillet", prefix+"Chamfer", "SurfaceOffset_Normals"))
        if count == 2:
            tools.append("Part_RuledSurface")
        tools.append("Std_Measure")
        return ("Edge" if count == 1 else f"{count} edges"), " ".join(tools)
    if kinds == {"Face"}:
        one_solid = len(rows) == 1 and rows[0].SubObjects and source and source.ShapeType == "Solid"
        tools = []
        if count == 1:
            planar = isinstance(shapes[0].Surface, Part.Plane)
            title = "Planar face" if planar else "Curved face"
            if planar:
                tools.append("PartDesign_NewSketch" if design else "Sketcher_NewSketch")
                if design:
                    tools.extend(("PartDesign_Pad", "PartDesign_Pocket"))
                tools.append("Part_Extrude")
            tools.append(offset)
            if one_solid and planar:
                tools.extend(("SurfaceOffset_Normals", "SurfaceOffset_ExtendToOpen"))
        else:
            title = f"{count} faces"
            tools.extend(("SurfaceOffset_Stitch", offset))
        if one_solid:
            tools.append("PartDesign_Thickness" if design and rows[0].Object.isDerivedFrom("PartDesign::Feature")
                         else "Part_Thickness")
        return title, " ".join(tools + ["Std_Measure"])
    if kinds == {"Solid"}:
        if count == 1:
            return "Solid", "Part_Offset SurfaceOffset_Offset SurfaceOffset_Normals Std_Measure"
        tools = "Part_Fuse Part_Cut Part_Common Part_XOR" if count == 2 else "Part_Fuse Part_Common"
        return f"{count} solids", tools + " Std_Measure"
    if kinds == {"Shell"} and count == 1:
        tools = [offset]
        if shapes[0].isClosed():
            tools.extend(("SurfaceOffset_Normals", "SurfaceOffset_MakeSolid"
                          if "SurfaceOffsetWorkbench" in benches else "Part_MakeSolid"))
        return "Shell", " ".join(tools + ["Std_Measure"])
    if kinds <= {"Wire", "Edge"} and count == 2:
        return "Profiles", "Part_Loft Part_RuledSurface Std_Measure"
    if kinds == {"Wire"} and count == 1:
        return "Wire", "Part_Extrude Part_MakeFace Part_Offset2D Std_Measure"
    return "Selection", "Std_Measure"


class Options(W.QWidget):
    def __init__(self):
        super().__init__()
        form = W.QFormLayout(self)
        form.setSpacing(14)
        self.mode = W.QComboBox()
        self.mode.addItems(MODES)
        self.shortcut = W.QComboBox()
        self.shortcut.addItems(list(KEYS))
        form.addRow("Activation", self.mode)
        form.addRow("Shortcut", self.shortcut)
        for text in (
                "Manual   ·   Select geometry in the 3D view or Model tree and press the shortcut.",
                "Automatic   ·   Show tools after a short pause in selection. The shortcut still works.",
                "Hover for help. Click a tool to run it in its workbench. Press Esc to dismiss.",
                "Tools depend on your selection and installed workbenches. Leave edit mode before using the toolbar."):
            label = W.QLabel(text)
            label.setWordWrap(True)
            form.addRow(label)

    def populate(self, values):
        self.mode.setCurrentText(values["ContextMode"])
        self.shortcut.setCurrentText(values["ContextShortcut"])

    def values(self):
        return {"ContextMode": self.mode.currentText(), "ContextShortcut": self.shortcut.currentText()}


class ContextToolbar(C.QObject):
    def __init__(self, owner, palette_module):
        super().__init__(owner)
        self.owner = owner
        self.window = owner.window
        self.app = W.QApplication.instance()
        self.module = palette_module
        self.panel = None
        self.buttons = {}
        self.running = True
        self.pending = C.QTimer(self)
        self.pending.setSingleShot(True)
        self.pending.timeout.connect(self.open)
        self.action = owner.menu.addAction("Contextual Toolbar")
        self.action.triggered.connect(self.from_menu)
        self.configure()
        self.app.installEventFilter(self)
        Gui.Selection.addObserver(self)
        self.window.workbenchActivated.connect(self.dismiss)
        if owner.pie.area:
            owner.pie.area.subWindowActivated.connect(self.dismiss)

    def configure(self):
        self.dismiss()
        self.mode = self.owner.current("ContextMode")
        self.shortcut = self.owner.current("ContextShortcut")
        self.action.setVisible(self.mode != "Disabled")
        self.action.setText(f"Contextual Toolbar    {self.shortcut}")

    def from_menu(self):
        self.pending.start(0)

    def changed(self, *args):
        if not self.running:
            return
        self.dismiss()
        if self.mode == "Automatic" and not self.owner.pie.wheel:
            self.pending.start(320)

    addSelection = changed
    removeSelection = changed
    setSelection = changed
    clearSelection = changed

    def open(self):
        if (not self.running or self.mode == "Disabled" or self.owner.pie.wheel
                or self.app.activeWindow() != self.window):
            return False
        if self.app.mouseButtons() != Qt.NoButton:
            if self.mode == "Automatic":
                self.pending.start(140)
            return False
        if not self.owner.pie.context(allow_tree=True):
            return False
        try:
            stamp = signature()
            if not stamp:
                return False
            palette = self.owner.palette
            benches = palette.workbenches()
            active = Gui.activeWorkbench().name()
            title, tools = suggestions(active, benches)
            keys = tools.split()
            entries = self.module["entries"](palette.lessons, benches, keys)
            items = [entries[key] for key in keys if key in entries]
            if not items:
                return False
            self.dismiss()
            self.owner.tips.dismiss()
            palette.icons.clear()
            palette.benches = benches
            self.build(title, items, stamp, active)
            return True
        except Exception as exc:
            self.dismiss()
            App.Console.PrintWarning(f"Aurora Contextual Toolbar: {exc}\n")
            return False

    def build(self, title, items, stamp, active):
        panel = self.panel = W.QFrame(self.window)
        panel.setObjectName("AuroraContext")
        panel.setFocusPolicy(Qt.NoFocus)
        layout = W.QHBoxLayout(panel)
        layout.setContentsMargins(5, 4, 5, 4)
        layout.setSpacing(3)
        kind = W.QLabel(title)
        kind.setObjectName("ContextKind")
        layout.addWidget(kind)
        lines = W.QVBoxLayout()
        lines.setSpacing(3)
        layout.addLayout(lines)
        space = self.window.width() - kind.sizeHint().width() - 40
        line = None
        used = 0
        for item in items:
            button = W.QToolButton(panel)
            button.setFocusPolicy(Qt.NoFocus)
            button.setObjectName(item.key)
            button.setIcon(self.owner.palette.icon(item))
            button.setIconSize(C.QSize(24,24))
            button.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            button.setText(CAPTIONS.get(item.key, item.title))
            button.setAccessibleName(item.title)
            button.setToolTip(f"{item.title} · {item.group}\n{item.tip}".strip())
            switch = item.bench and item.bench != active
            enabled = (self.owner.palette.benches[item.bench][2] if switch
                       else item.loaded and Gui.isCommandActive(item.key))
            button.setEnabled(enabled)
            button.clicked.connect(lambda checked=False, entry=item: self.run(entry, stamp))
            self.buttons[button] = item
            button.ensurePolished()
            width = button.sizeHint().width()+3
            if line is None or used+width > space:
                line = W.QHBoxLayout()
                line.setSpacing(3)
                line.setAlignment(Qt.AlignLeft)
                lines.addLayout(line)
                used = 0
            used += width
            line.addWidget(button)
        panel.adjustSize()
        pos = self.window.mapFromGlobal(G.QCursor.pos())
        x = min(pos.x()-panel.width()//2, self.window.width()-panel.width()-4)
        y = pos.y()+20
        if y+panel.height() > self.window.height()-4:
            y = pos.y()-panel.height()-16
        panel.move(max(4,x),max(4,y))
        panel.show()
        panel.raise_()
        self.reveal = C.QPropertyAnimation(panel,b"pos",panel)
        self.reveal.setDuration(110)
        self.reveal.setStartValue(panel.pos()+C.QPoint(0,5))
        self.reveal.setEndValue(panel.pos())
        self.reveal.setEasingCurve(C.QEasingCurve.OutCubic)
        self.reveal.start()

    def run(self, item, stamp):
        self.dismiss()

        def valid():
            return self.running and not self.module["blocked"]() and stamp == signature()

        def dispatch():
            if valid():
                self.owner.palette.dispatch(item, valid)

        C.QTimer.singleShot(0, dispatch)

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == E.KeyPress:
            if event.key() in (Qt.Key_Shift, Qt.Key_Control, Qt.Key_Alt):
                return False
            if (event.key() == Qt.Key_Q and event.modifiers() == KEYS.get(self.shortcut)
                    and obj == self.app.focusWidget() and self.mode != "Disabled"):
                if event.isAutoRepeat():
                    return False
                if self.panel:
                    self.dismiss()
                    return True
                return self.open()
            if self.panel or self.pending.isActive():
                visible = self.panel is not None
                self.dismiss()
                return visible and event.key() == Qt.Key_Escape
        if not self.panel:
            return False
        if kind == E.ToolTip and obj in self.buttons and self.owner.current("Animated"):
            item = self.buttons[obj]
            lesson = self.owner.palette.lessons.get(item.key)
            if lesson or item.key in self.module["SURFACE"]:
                style, hint = lesson or ("command", "")
                return self.owner.tips.show_card(
                    obj, (style, hint or item.tip, f"{item.title} · {item.group}", item.key),
                    self.module["movie_widget"](item.key))
        if (kind == E.MouseButtonPress and isinstance(obj, W.QWidget)
                and obj is not self.panel and not self.panel.isAncestorOf(obj)):
            self.dismiss()
        elif kind in (E.ApplicationDeactivate, E.Wheel) or (
                obj == self.window and kind in (E.Resize, E.WindowDeactivate, E.Close)):
            self.dismiss()
        return False

    def dismiss(self, *args):
        self.pending.stop()
        if self.panel:
            if self.owner.tips.button in self.buttons:
                self.owner.tips.dismiss()
            self.panel.hide()
            self.panel.deleteLater()
            self.panel = None
            self.buttons.clear()

    def stop(self):
        self.running = False
        self.dismiss()
        Gui.Selection.removeObserver(self)
        self.app.removeEventFilter(self)
        self.window.workbenchActivated.disconnect(self.dismiss)
        if self.owner.pie.area:
            self.owner.pie.area.subWindowActivated.disconnect(self.dismiss)
