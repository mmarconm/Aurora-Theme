"""A read-only hierarchy with explicit selection and visibility actions."""
from pathlib import Path
import runpy

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore as C, QtGui as G, QtWidgets as W

Qt = C.Qt
GROUP = runpy.run_path(str(Path(__file__).with_name("tree_groups.py")))
MODES = ("By Type", "By Workbench", "By Visibility", "By Status")
ROLE = Qt.UserRole


class Objects(W.QTreeWidget):
    action = C.Signal(object, int)

    def mousePressEvent(self, event):
        pos = event.pos()
        item = self.itemAt(pos)
        column = self.columnAt(pos.x())
        if item and not item.parent() and column == 0 and event.button() == Qt.LeftButton:
            item.setExpanded(not item.isExpanded())
            return
        if item and column > 0 and event.button() == Qt.LeftButton:
            self.action.emit(item, column)
            return
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Space and self.currentItem():
            if not event.isAutoRepeat():
                self.action.emit(self.currentItem(), 1)
            return
        super().keyPressEvent(event)


class SmartTree(C.QObject):
    def __init__(self, owner, blocked):
        super().__init__(owner)
        self.owner, self.window, self.blocked = owner, owner.window, blocked
        self.dock = None
        self.uid = None
        self.eyes = GROUP["eye_icons"]()
        self.busy = False
        self.expanded = {}
        self.rows = {}
        self.timer = C.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.refresh)
        self.action = owner.menu.addAction("Smart Tree")
        self.action.triggered.connect(self.open)
        self.start = C.QTimer(self)
        self.start.setSingleShot(True)
        self.start.timeout.connect(self.attach)
        self.start.start(300)

    def attach(self, explicit=False):
        if self.dock or not self.owner.active():
            return
        model = self.window.findChild(W.QDockWidget, "Model")
        if model is None and not explicit:
            return
        side = self.window.dockWidgetArea(model) if model else Qt.NoDockWidgetArea
        tabify = model and not model.isFloating() and side != Qt.NoDockWidgetArea and not model.isHidden()
        if not tabify and not explicit:
            return
        dock = self.dock = W.QDockWidget("Smart Tree", self.window)
        dock.setObjectName("AuroraSmartTree")
        title = W.QWidget()
        title.setObjectName("SmartTitle")
        bar = W.QHBoxLayout(title)
        bar.setContentsMargins(8, 2, 3, 2)
        bar.setSpacing(3)
        self.document = W.QLabel()
        self.document.setTextFormat(Qt.PlainText)
        self.document.setSizePolicy(W.QSizePolicy.Ignored, W.QSizePolicy.Preferred)
        self.document.setAttribute(Qt.WA_TransparentForMouseEvents)
        bar.addWidget(self.document, 1)
        for icon, tip, callback in (("restore", "Float or dock", lambda: dock.setFloating(not dock.isFloating())),
                                    ("close", "Close Smart Tree", dock.close)):
            button = W.QToolButton()
            button.setIcon(G.QIcon("aurorapixeldark:" + icon + ".svg"))
            button.setIconSize(C.QSize(12, 12))
            button.setFixedSize(19, 19)
            button.setToolTip(tip)
            button.setAccessibleName(tip)
            bar.addWidget(button)
            button.clicked.connect(callback)
        dock.setTitleBarWidget(title)
        panel = W.QWidget()
        panel.setObjectName("SmartPanel")
        dock.setWidget(panel)
        layout = W.QVBoxLayout(panel)
        layout.setContentsMargins(5, 6, 5, 4)
        layout.setSpacing(5)
        self.search = W.QLineEdit()
        self.search.setPlaceholderText("Search name or type…")
        self.search.setClearButtonEnabled(True)
        layout.addWidget(self.search)
        controls = W.QHBoxLayout()
        controls.setSpacing(3)
        self.mode = W.QComboBox()
        self.mode.addItems(MODES)
        self.mode.setCurrentText(self.owner.prefs.GetString("TreeGrouping", MODES[0]))
        controls.addWidget(self.mode, 1)
        tree = self.tree = Objects()
        for label, tip, callback in (("+", "Expand all", tree.expandAll), ("−", "Collapse all", tree.collapseAll)):
            button = W.QToolButton()
            button.setText(label)
            button.setToolTip(tip)
            button.setAccessibleName(tip)
            button.setFixedSize(24, 24)
            button.clicked.connect(callback)
            controls.addWidget(button)
        layout.addLayout(controls)
        tree.setColumnCount(3)
        tree.setHeaderHidden(True)
        tree.setIndentation(14)
        tree.setIconSize(C.QSize(18, 18))
        tree.setSelectionMode(W.QAbstractItemView.ExtendedSelection)
        tree.setUniformRowHeights(True)
        tree.header().setStretchLastSection(False)
        tree.header().setSectionResizeMode(0, W.QHeaderView.Stretch)
        tree.header().setMinimumSectionSize(20)
        for col in (1, 2):
            tree.header().setSectionResizeMode(col, W.QHeaderView.Fixed)
            tree.setColumnWidth(col, 24)
        layout.addWidget(tree)
        self.footer = W.QLabel()
        self.footer.setObjectName("SmartCount")
        layout.addWidget(self.footer)
        tree.action.connect(self.act)
        tree.itemSelectionChanged.connect(self.select)
        tree.itemExpanded.connect(lambda item: self.remember(item, True))
        tree.itemCollapsed.connect(lambda item: self.remember(item, False))
        self.search.textChanged.connect(self.schedule)
        self.mode.currentTextChanged.connect(self.change_mode)
        dock.visibilityChanged.connect(self.schedule)
        App.addDocumentObserver(self)
        Gui.Selection.addObserver(self)
        current = next((d for d in [model] + self.window.tabifiedDockWidgets(model)
                        if not d.isHidden() and d.geometry().right() > 0), model) if tabify else None
        self.window.addDockWidget(side if tabify else Qt.LeftDockWidgetArea, dock)
        if tabify:
            self.window.tabifyDockWidget(model, dock)
        dock.show()
        if current and not explicit:
            current.raise_()
        self.schedule()

    def open(self):
        self.attach(True)
        if self.dock:
            self.dock.show()
            self.dock.raise_()
            self.refresh()

    def change_mode(self, mode):
        self.owner.prefs.SetString("TreeGrouping", mode)
        self.refresh()

    def remember(self, item, expanded):
        if not self.busy and not self.search.text():
            self.expanded[self.mode.currentText(), item.data(0, ROLE)] = expanded

    def schedule(self, *args):
        if self.dock and self.dock.isVisible():
            self.timer.start(70)

    slotActivateDocument = schedule
    slotRelabelDocument = schedule
    slotCreatedDocument = schedule
    slotDeletedDocument = schedule
    slotCreatedObject = schedule
    slotDeletedObject = schedule
    slotRecomputedDocument = schedule
    slotUndoDocument = schedule
    slotRedoDocument = schedule

    def slotChangedObject(self, obj, prop):
        if prop in ("Visibility", "Label", "Shape"):
            self.schedule()

    def refresh(self):
        if not self.dock or not self.dock.isVisible():
            return
        self.timer.stop()
        self.busy = True
        self.tree.setUpdatesEnabled(False)
        try:
            self.populate(App.ActiveDocument)
        finally:
            self.tree.setUpdatesEnabled(True)
            self.busy = False
        self.highlight()

    def populate(self, doc):
        tree = self.tree
        scroll = tree.verticalScrollBar().value()
        tree.clear()
        self.rows.clear()
        self.uid = doc.Uid if doc else None
        self.document.setText(doc.Label if doc else "Smart Tree")
        self.document.setToolTip(self.document.text())
        if not doc:
            self.footer.setText("Open a document to get started")
            return
        self.favorite_key = "TreeStars_" + self.uid.replace("-", "")
        self.stars = set(filter(None, self.owner.prefs.GetString(self.favorite_key, "").split(",")))
        query = self.search.text().casefold().split()
        mode = self.mode.currentIndex()
        groups = {}
        objects = doc.Objects
        matches = errors = 0
        for obj in objects:
            if obj.ViewObject is None:
                continue
            try:
                category, source = GROUP["classify"](obj)
            except (AttributeError, RuntimeError, TypeError):
                category = source = "Other"
            status = GROUP["status"](obj)
            visible = obj.ViewObject.Visibility
            title = (category, source, "Visible" if visible else "Hidden", status)[mode]
            text = " ".join((obj.Label, obj.Name, obj.TypeId, category, source, title)).casefold()
            if not all(word in text for word in query):
                continue
            matches += 1
            errors += status == "Errors"
            row = (obj, visible, status)
            groups.setdefault(title, []).append(row)
            if obj.Name in self.stars:
                groups.setdefault("Favorites", []).append(row)
        color = self.owner.accent_colors()[0]
        order = ("Favorites", "Errors", "Pending", "Visible", "Hidden") + GROUP["GROUPS"]

        def rank(title):
            return (order.index(title) if title in order else len(order), title)

        for title in sorted(groups, key=rank):
            entries = groups[title]
            count = sum(status == "Errors" for _, _, status in entries)
            label = f"{title}   {len(entries)}" + ("   !" if count and title != "Errors" else "")
            folder = W.QTreeWidgetItem(tree, [label])
            folder.setData(0, ROLE, title)
            folder.setFlags(folder.flags() & ~Qt.ItemIsSelectable)
            folder.setIcon(0, GROUP["folder"](title, color))
            folder.setForeground(0, G.QColor("#ff9393" if count else color))
            folder.setToolTip(0, label + (f"  ·  Errors: {count}" if count else ""))
            font = folder.font(0)
            font.setBold(True)
            folder.setFont(0, font)
            self.eye(folder, sum(v for _, v, _ in entries), len(entries))
            for obj, visible, status in entries:
                item = W.QTreeWidgetItem(folder, [obj.Label])
                item.setData(0, ROLE, obj.Name)
                self.rows.setdefault(obj.Name, []).append(item)
                icon = obj.ViewObject.Icon
                if icon:
                    item.setIcon(0, icon)
                item.setToolTip(0, f"{obj.Label}  ·  {obj.Name}\n{obj.TypeId}\n{obj.getStatusString()}")
                if status == "Errors" or not visible:
                    item.setForeground(0, G.QColor("#ff9393" if status == "Errors" else "#a3abb3"))
                self.eye(item, int(visible), 1)
                star = obj.Name in self.stars
                item.setText(2, "★" if star else "☆")
                item.setForeground(2, G.QColor("#ffd389" if star else "#868e98"))
                item.setTextAlignment(2, Qt.AlignCenter)
                item.setToolTip(2, "Remove favorite" if star else "Add to favorites")
            folder.setExpanded(bool(query) or self.expanded.get((self.mode.currentText(), title),
                                                               title == "Favorites" or len(groups) == 1))
        tree.verticalScrollBar().setValue(scroll)
        summary = f"{matches} / {len(objects)} objects" if matches else "No matching objects" if query else "No objects"
        if errors:
            summary += f"    ·    {errors} " + ("error" if errors == 1 else "errors")
        self.footer.setText(summary)
        self.footer.setToolTip(doc.Label)

    def eye(self, item, visible, total):
        state = "all" if visible == total else "some" if visible else "none"
        item.setIcon(1, self.eyes[state])
        item.setToolTip(1, ("Hide" if state == "all" else "Show") +
                        (" listed objects" if not item.parent() else " object"))

    def act(self, item, column):
        doc = App.ActiveDocument
        if not doc or doc.Uid != self.uid or self.timer.isActive():
            self.refresh()
            return
        name = item.data(0, ROLE)
        if column == 2 and item.parent():
            self.stars.symmetric_difference_update({name})
            self.owner.prefs.SetString(self.favorite_key, ",".join(sorted(self.stars)))
            self.schedule()
        elif column == 1:
            if self.blocked():
                self.footer.setText("Finish the current operation first")
                return
            names = [name] if item.parent() else [item.child(i).data(0, ROLE) for i in range(item.childCount())]
            objects = [doc.getObject(key) for key in names]
            if not objects or not all(objects):
                return
            show = not all(obj.ViewObject.Visibility for obj in objects)
            if doc.HasPendingTransaction:
                self.footer.setText("Finish the current operation first")
                return
            doc.openTransaction("Smart Tree visibility")
            try:
                for obj in objects:
                    if obj.ViewObject.Visibility != show:
                        obj.ViewObject.Visibility = show
                doc.commitTransaction()
            except Exception as exc:
                doc.abortTransaction()
                App.Console.PrintWarning(f"Aurora Smart Tree: {exc}\n")
            self.schedule()

    def select(self):
        doc = App.ActiveDocument
        if self.busy or not doc or doc.Uid != self.uid or self.blocked():
            return
        names = list(dict.fromkeys(item.data(0, ROLE) for item in self.tree.selectedItems()))
        previous = [ref.ObjectName for ref in Gui.Selection.getSelectionEx(doc.Name, 0)]
        ordered = [name for name in previous if name in names]
        ordered.extend(name for name in names if name not in previous)
        self.busy = True
        try:
            Gui.Selection.clearSelection(doc.Name)
            for name in ordered:
                obj = doc.getObject(name)
                if obj:
                    Gui.Selection.addSelection(obj)
        finally:
            self.busy = False

    def highlight(self, *args):
        doc = App.ActiveDocument
        if self.busy or not self.dock or not self.dock.isVisible() or not doc or doc.Uid != self.uid:
            return
        self.busy = True
        try:
            self.tree.clearSelection()
            for ref in Gui.Selection.getSelectionEx(doc.Name, 0):
                for item in self.rows.get(ref.ObjectName, ()):
                    item.setSelected(True)
        finally:
            self.busy = False

    addSelection = highlight
    removeSelection = highlight
    clearSelection = highlight
    setSelection = highlight

    def stop(self):
        self.start.stop()
        self.timer.stop()
        self.busy = True
        if self.dock:
            App.removeDocumentObserver(self)
            Gui.Selection.removeObserver(self)
            dock, self.dock = self.dock, None
            self.window.removeDockWidget(dock)
            dock.setParent(None)
            dock.deleteLater()
