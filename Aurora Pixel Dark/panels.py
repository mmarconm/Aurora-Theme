"""Pixel dock refinements. Keep native editors, task widgets and signal connections."""
from PySide import QtCore as C, QtGui as G, QtWidgets as W

E = C.QEvent
Qt = C.Qt


class Panels(C.QObject):
    def __init__(self, owner):
        super().__init__(owner)
        self.window = owner.window
        self.app = W.QApplication.instance()
        self.tasks = self.window.findChild(W.QDockWidget, "Tasks")
        self.pending = set()
        self.transform = None
        self.timer = C.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.sync)
        self.app.installEventFilter(self)
        self.timer.start(0)

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind in (E.Show, E.Resize, E.Move) and isinstance(obj, W.QLineEdit) and obj.inherits("Gui::ExpLineEdit"):
            self.pending.add(obj)
            self.timer.start(0)
        elif obj is self.tasks and kind in (E.Resize, E.Show, E.Hide):
            self.timer.start(0)
        elif kind in (E.Show, E.Hide) and isinstance(obj, W.QWidget) and (
                obj.objectName() == "Gui__TaskTransformDialog" or obj.inherits("Gui::TaskView::TaskPanel")):
            self.timer.start(0)
        return False

    def schedule(self, *args):
        self.timer.start(0)

    def sync(self):
        pending, self.pending = self.pending, set()
        for edit in pending:
            try:
                viewport = edit.parentWidget()
                tree = viewport.parentWidget() if viewport else None
                if not tree or not tree.inherits("Gui::TreeWidget") or not edit.isVisible():
                    continue
                row = tree.visualRect(tree.currentIndex())
                if not row.isValid():
                    continue
                height = max(28, edit.fontMetrics().height()+8)
                width = viewport.width()-edit.x()-5
                top = max(0, min(viewport.height()-height, row.top()+(row.height()-height)//2))
                if width > 32:
                    edit.setGeometry(edit.x(), top, width, height)
            except RuntimeError:
                continue
        self.tasks = self.window.findChild(W.QDockWidget, "Tasks")
        if not self.tasks:
            return

        form = next((x for x in self.tasks.findChildren(W.QWidget, "Gui__TaskTransformDialog")
                     if x.isVisible()), None)
        if self.transform and self.transform.form is not form:
            self.transform.restore()
            self.transform = None
        if form and not self.transform:
            self.transform = Transform.create(form, self.tasks, self.parent().accent_colors()[0])
            if self.transform:
                form.destroyed.connect(self.schedule)
        if self.transform:
            self.transform.fit()

    def stop(self):
        self.app.removeEventFilter(self)
        if self.transform:
            try:
                self.transform.form.destroyed.disconnect(self.schedule)
            except RuntimeError:
                pass
        self.timer.stop()
        self.pending.clear()
        if self.transform:
            self.transform.restore()
            self.transform = None


class Transform(C.QObject):
    """Compact the known Transform dialog without replacing its native task stack."""

    @classmethod
    def create(cls, form, dock, accent):
        panel = form
        while panel and not panel.inherits("Gui::TaskView::TaskPanel"):
            panel = panel.parentWidget()
        if not panel or not isinstance(panel.layout(), W.QVBoxLayout):
            return None
        scroll = panel.findChild(W.QScrollArea)
        box = panel.findChild(W.QDialogButtonBox)
        header = next((h for h in panel.findChildren(W.QFrame) if h.inherits("QSint::TaskHeader")), None)
        origin = form.findChild(W.QGroupBox, "transformOriginGroupBox")
        utilities = form.findChild(W.QGroupBox, "groupBox")
        snap = form.findChild(W.QLabel, "snappingLabel")
        if not (scroll and box and header and header.layout() and origin and utilities and snap
                and isinstance(origin.layout(), W.QGridLayout) and isinstance(utilities.layout(), W.QVBoxLayout)):
            return None
        control = box.parentWidget()
        for i in range(panel.layout().count()):
            layout = panel.layout().itemAt(i).layout()
            if (isinstance(layout, W.QVBoxLayout) and layout.count() == 2 and
                    layout.indexOf(control) == 0 and layout.indexOf(scroll) == 1):
                return cls(form, panel, dock, scroll, header, layout, box, origin, snap, utilities, accent)
        return None

    def __init__(self, form, panel, dock, scroll, header, layout, box, origin, snap, utilities, accent):
        super().__init__(panel)
        self.form, self.panel, self.dock, self.scroll = form, panel, dock, scroll
        self.undo = []
        self.added = []
        self.drag = self.pos = None
        self.pin = self.handle = None
        self.fit_timer = C.QTimer(self)
        self.fit_timer.setSingleShot(True)
        self.fit_timer.timeout.connect(self.fit)
        self.margins = panel.layout().contentsMargins()
        self.undo.append((panel.layout().setContentsMargins, self.margins))
        self.change(layout.setDirection, layout.direction(), W.QBoxLayout.BottomToTop)
        self.change(header.setFixedHeight, header.height(), 32)
        group = header.parentWidget()
        self.change(group.setStyleSheet, group.styleSheet(),
                    "Gui--TaskTransform {border: 1px solid #383c42; border-radius: 5px;}"
                    "QSint--TaskHeader {border: none; background: #33363b;}")
        self.change(origin.setTitle, origin.title(), "")
        for widget in (scroll.widget(), form, origin, utilities):
            grid = widget.layout()
            margin = 0 if widget == scroll.widget() else 4
            self.change(grid.setContentsMargins, grid.contentsMargins(), C.QMargins(margin, margin, margin, margin))
        for widget in (form, origin, form.findChild(W.QWidget, "positionStackWidget"),
                       form.findChild(W.QWidget, "rotationStackWidget")):
            if widget and isinstance(widget.layout(), W.QGridLayout):
                grid = widget.layout()
                self.change(grid.setVerticalSpacing, grid.verticalSpacing(), 3)
        control = box.parentWidget()
        self.undo.append((control.setAttribute, Qt.WA_StyledBackground, control.testAttribute(Qt.WA_StyledBackground)))
        control.setAttribute(Qt.WA_StyledBackground, True)
        self.change(control.setStyleSheet, control.styleSheet(),
                    "Gui--TaskView--TaskEditControl {background: #292b30; border-top: 1px solid #404349; border-radius: 4px;}")
        self.change(control.layout().setContentsMargins, control.layout().contentsMargins(), C.QMargins(10, 9, 10, 9))
        self.change(box.setCenterButtons, box.centerButtons(), False)
        for button in box.buttons():
            self.change(button.setMinimumWidth, button.minimumWidth(), 82)
            if box.buttonRole(button) == W.QDialogButtonBox.AcceptRole:
                self.change(button.setStyleSheet, button.styleSheet(),
                            "QPushButton:enabled {background: %s; color: #18191c; font-weight: bold;}"
                            "QPushButton:hover:enabled {background: %s;}" % (accent, G.QColor(accent).lighter(110).name()))
        increments = [form.findChild(W.QWidget, name) for name in (
            "translationIncrementLabel", "rotationIncrementLabel", "translationIncrementSpinBox", "rotationIncrementSpinBox")]
        if all(increments):
            row = origin.layout().getItemPosition(origin.layout().indexOf(snap))[0]
            self.change(snap.setHidden, snap.isHidden(), True)
            toggle = self.fold(origin, snap.text().replace("<b>", "").replace("</b>", ""), increments)
            origin.layout().addWidget(toggle, row, 0, 1, 2)
        children = [x for x in utilities.children() if isinstance(x, W.QWidget) and not x.isHidden()]
        if children:
            toggle = self.fold(utilities, utilities.title(), children)
            self.change(utilities.setTitle, utilities.title(), "")
            utilities.layout().insertWidget(0, toggle)
        if self.overlay():
            self.handle = W.QLabel("• • •", header)
            self.handle.setAlignment(Qt.AlignCenter)
            self.handle.setMinimumWidth(50)
            self.handle.setCursor(Qt.SizeAllCursor)
            self.handle.setToolTip("Drag within the Tasks overlay")
            header.layout().addWidget(self.handle)
            self.pin = W.QToolButton(header)
            self.pin.setObjectName("AuroraPin")
            self.pin.setText("Pin")
            self.pin.setCheckable(True)
            self.pin.setToolTip("Keep this panel in place")
            self.pin.setFocusPolicy(Qt.NoFocus)
            self.handle.installEventFilter(self)
            self.pin.toggled.connect(self.lock)
            header.layout().addWidget(self.pin)
            self.added.extend((self.pin, self.handle))
        self.fit_timer.start(0)

    def change(self, setter, old, new):
        self.undo.append((setter, old))
        setter(new)

    def fold(self, group, title, fields):
        button = W.QToolButton(group)
        button.setObjectName("AuroraFold")
        button.setCheckable(True)
        button.setText(title)
        button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        button.setArrowType(Qt.RightArrow)
        self.added.append(button)
        for field in fields:
            self.change(field.setHidden, field.isHidden(), True)

        def expand(on):
            button.setArrowType(Qt.DownArrow if on else Qt.RightArrow)
            for field in fields:
                field.setVisible(on)
            self.fit_timer.start(0)
        button.toggled.connect(expand)
        return button

    def overlay(self):
        parent = self.dock.parentWidget()
        return parent and parent.inherits("Gui::OverlaySplitter")

    def lock(self, on):
        self.pin.setText("Pinned" if on else "Pin")
        self.handle.setEnabled(not on)

    def eventFilter(self, obj, event):
        if obj is self.handle and self.pin and not self.pin.isChecked():
            if event.type() == E.MouseButtonPress and event.button() == Qt.LeftButton:
                self.drag = event.globalPos() - self.scroll.pos()
                return True
            if event.type() == E.MouseMove and self.drag is not None:
                self.pos = event.globalPos() - self.drag
                self.fit()
                return True
            if event.type() == E.MouseButtonRelease:
                self.drag = None
                return True
        return False

    def fit(self):
        try:
            if not self.form.isVisible():
                return
            if not self.overlay():
                self.panel.layout().setContentsMargins(self.margins)
                return
            content = self.scroll.widget()
            content.layout().activate()
            needed = content.minimumSizeHint()
            w, h = self.panel.width(), self.panel.height()
            height = min(h, needed.height()+54)
            width = min(w, max(320, needed.width()+18))
            dx, dy = w-width, h-height
            x = min(dx, max(0, self.pos.x())) if self.pos else max(0, dx-10)
            y = min(dy, max(0, self.pos.y())) if self.pos else dy//2
            self.panel.layout().setContentsMargins(x, y, dx-x, dy-y)
        except RuntimeError:
            return

    def restore(self):
        for widget in self.added:
            try:
                widget.hide()
                widget.deleteLater()
            except RuntimeError:
                pass
        self.added.clear()
        for setter, *args in reversed(self.undo):
            try:
                setter(*args)
            except RuntimeError:
                pass
        self.undo.clear()
        try:
            self.fit_timer.stop()
            self.deleteLater()
        except RuntimeError:
            pass
