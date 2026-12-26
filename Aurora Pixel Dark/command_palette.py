"""Search FreeCAD's registered commands and known tools from unloaded workbenches."""
from dataclasses import dataclass
from html import unescape
from pathlib import Path
import re
import unicodedata

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore as C, QtGui as G, QtWidgets as W

Qt = C.Qt
SHORTCUTS = ("Ctrl+Alt+P", "Shift+P", "Ctrl+Shift+K", "Ctrl+K", "Menu only")
MODULES = {"FEM": "Fem", "MeshPart": "Mesh", "Reen": "ReverseEngineering",
           "Arch": "BIM", "Path": "CAM", "Materials": "Material"}
SURFACE = {
    "SurfaceOffset_Inspector": ("Surface Inspector", "inspector"),
    "SurfaceOffset_Stitch": ("Smart Stitch", "stitch"),
    "SurfaceOffset_MakeSolid": ("Make Solid", "solid"),
    "SurfaceOffset_Offset": ("Native Offset", "offset"),
    "SurfaceOffset_Normals": ("Offset Normals", "normals"),
    "SurfaceOffset_EndCaps": ("Rebuild End Caps", "caps"),
    "SurfaceOffset_ExtendToOpen": ("Extend to Open", "extend"),
}
HELP = Path(__file__).resolve().parents[2] / "SurfaceOffset" / "surface_offset" / "resources" / "help"


def clean(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text or "")).split())


def normalize(text):
    value = unicodedata.normalize("NFKD", text.casefold())
    return "".join(ch for ch in value if ch.isalnum())


def humanize(key):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", key.partition("_")[2].replace("_", " "))


@dataclass
class Entry:
    key: str
    title: str
    group: str
    bench: str
    shortcut: str
    tip: str
    pixmap: str
    loaded: bool

    def __post_init__(self):
        self.label = normalize(self.title)
        self.id_text = normalize(self.key)
        self.text = self.label + " " + self.id_text + " " + normalize(self.group)
        self.description = normalize(self.tip)


def movie_widget(key):
    if key not in SURFACE:
        return None
    path = HELP / (SURFACE[key][1]+".gif")
    if not path.is_file():
        return None
    movie = G.QMovie(str(path))
    if not movie.isValid():
        return None
    widget = W.QLabel()
    widget.setAlignment(Qt.AlignCenter)
    movie.setParent(widget)
    movie.jumpToFrame(0)
    movie.setScaledSize(movie.currentPixmap().size().scaled(244,130,Qt.KeepAspectRatio))
    widget.setMovie(movie)
    movie.start()
    return widget


def entries(lessons, benches, keys=None):
    registered = set(Gui.Command.listAll())
    result = {}
    candidates = keys if keys is not None else registered | set(lessons) | set(SURFACE)
    for key in candidates:
        prefix = key.partition("_")[0]
        bench = MODULES.get(prefix, prefix) + "Workbench"
        if bench not in benches:
            bench = ""
        loaded = key in registered
        if (not loaded and not bench) or re.match(r"^(Part|PartDesign|Sketcher|TechDraw)_Comp[A-Z]", key):
            continue
        if key.startswith(("Std_Test", "Std_MDITest")) or key in (
                "Std_Workbench", "Std_WindowsMenu", "PartDesign_WizardShaftCallBack"):
            continue
        info = {}
        shortcut = ""
        if loaded:
            try:
                cmd = Gui.Command.get(key)
                info = cmd.getInfo()
                shortcut = cmd.getShortcut()
                if len(cmd.getAction()) > 1:
                    continue
            except (AttributeError, RuntimeError, TypeError):
                continue
            if not info.get("menuText"):
                continue
        title = info.get("menuText") or (SURFACE[key][0] if key in SURFACE else humanize(key))
        title = title.replace("&&", "\0").replace("&", "").replace("\0", "&").strip()
        if not title:
            continue
        group = benches[bench][0] if bench else ("FreeCAD" if prefix == "Std" else prefix)
        tip = clean(info.get("toolTip") or info.get("statusTip")) or lessons.get(key, ("",""))[1]
        result[key] = Entry(key, title, group, bench, shortcut, tip, info.get("pixmap") or key, loaded)
    return result


def blocked():
    doc = Gui.activeDocument()
    return bool(Gui.Control.activeDialog() or getattr(App, "activeDraftCommand", None)
                or (doc and doc.getInEdit()))


def conflict(shortcut):
    if shortcut == "Menu only":
        return False
    lookup = getattr(Gui.Command, "listByShortcut", None)
    if lookup:
        return bool(lookup(shortcut))
    return any(action.shortcut().toString() == shortcut for action in
               Gui.getMainWindow().findChildren(G.QAction) if action.text() != "Command Palette…")


class Palette(W.QDialog):
    def __init__(self, owner, previews, workbenches):
        super().__init__(owner.window, Qt.Dialog | Qt.FramelessWindowHint)
        self.owner = owner
        self.workbenches = workbenches
        self.lessons = previews["LESSONS"]
        self.lesson = previews["Lesson"]
        self.preview = None
        self.movie = None
        self.running = True
        self.data = {}
        self.icons = {}
        self.favorites = self.read("PaletteFavorites")
        self.history = self.read("PaletteHistory")
        self.setObjectName("AuroraPalette")
        self.setWindowTitle("Command Palette")
        self.setWindowModality(Qt.WindowModal)
        self.action = owner.menu.addAction("Command Palette…")
        self.action.triggered.connect(self.launch)
        owner.window.addAction(self.action)
        self.configure()
        layout = W.QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 12)
        head = W.QHBoxLayout()
        heading = W.QLabel("Command Palette")
        heading.setObjectName("AuroraHeading")
        head.addWidget(heading)
        head.addStretch()
        self.filters = W.QButtonGroup(self)
        for i, label in enumerate(("All", "Favorites", "Recent")):
            button = W.QPushButton(label)
            button.setCheckable(True)
            button.setAutoDefault(False)
            self.filters.addButton(button, i)
            button.setChecked(i == 0)
            button.clicked.connect(self.refresh)
            head.addWidget(button)
        layout.addLayout(head)
        self.search = W.QLineEdit()
        self.search.setPlaceholderText("Search commands, workbenches or command IDs…")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.refresh)
        self.search.installEventFilter(self)
        layout.addWidget(self.search)
        body = W.QHBoxLayout()
        self.results = W.QTreeWidget()
        self.results.setColumnCount(2)
        self.results.setHeaderHidden(True)
        self.results.setRootIsDecorated(False)
        self.results.setUniformRowHeights(True)
        self.results.setIconSize(C.QSize(20,20))
        self.results.setMinimumWidth(300)
        self.results.setMinimumHeight(265)
        self.results.header().setStretchLastSection(False)
        self.results.header().setSectionResizeMode(0, W.QHeaderView.Stretch)
        self.results.header().setSectionResizeMode(1, W.QHeaderView.Fixed)
        self.results.setColumnWidth(1, 116)
        self.results.currentItemChanged.connect(self.describe)
        self.results.itemActivated.connect(self.execute)
        self.results.verticalScrollBar().valueChanged.connect(self.fill_icons)
        body.addWidget(self.results, 1)
        details = W.QWidget()
        details.setFixedWidth(254)
        panel = W.QVBoxLayout(details)
        panel.setContentsMargins(10, 4, 0, 4)
        self.title = self.label("AuroraHeading")
        panel.addWidget(self.title)
        self.art = W.QVBoxLayout()
        panel.addLayout(self.art)
        self.note = self.label("PaletteHelp")
        self.note.setMaximumHeight(94)
        panel.addWidget(self.note)
        self.code = self.label("PaletteCode")
        panel.addWidget(self.code)
        panel.addStretch()
        self.favorite = W.QPushButton()
        self.favorite.setAutoDefault(False)
        self.favorite.clicked.connect(self.toggle)
        panel.addWidget(self.favorite)
        body.addWidget(details)
        layout.addLayout(body)
        footer = W.QHBoxLayout()
        self.status = self.label("PaletteStatus")
        footer.addWidget(self.status, 1)
        close = W.QPushButton("Esc  ·  Close")
        close.setAutoDefault(False)
        close.clicked.connect(self.reject)
        footer.addWidget(close)
        self.run_button = W.QPushButton("Run")
        self.run_button.setDefault(True)
        self.run_button.clicked.connect(self.execute)
        footer.addWidget(self.run_button)
        layout.addLayout(footer)
        self.resize(708, 425)

    def label(self, name):
        label = W.QLabel()
        label.setObjectName(name)
        label.setTextFormat(Qt.PlainText)
        label.setWordWrap(True)
        return label

    def read(self, field):
        return list(filter(None, self.owner.prefs.GetString(field, "").split(",")))

    def configure(self):
        shortcut = self.owner.current("PaletteShortcut")
        if shortcut not in SHORTCUTS or shortcut == "Menu only" or conflict(shortcut):
            shortcut = ""
        self.action.setShortcut(G.QKeySequence(shortcut))

    def launch(self):
        if not self.running or not self.owner.active() or W.QApplication.activeModalWidget():
            return
        self.owner.pie.cancel()
        self.owner.tips.dismiss()
        self.benches = self.workbenches()
        self.data = entries(self.lessons, self.benches)
        self.active = Gui.activeWorkbench().name()
        self.icons.clear()
        self.filters.button(0).setChecked(True)
        self.search.blockSignals(True)
        self.search.clear()
        self.search.blockSignals(False)
        self.refresh()
        self.move(self.owner.window.frameGeometry().center()-self.rect().center())
        self.show()
        self.raise_()
        self.activateWindow()
        self.search.setFocus()

    def icon(self, item):
        if item.key not in self.icons:
            image = G.QIcon()
            if item.loaded:
                actions = Gui.Command.get(item.key).getAction()
                if actions:
                    image = actions[0].icon()
            if image.isNull() and item.key in SURFACE:
                path = Path(__file__).parent / "icons" / "AuroraPixelDark" / "scalable" / (item.key + ".svg")
                if not path.is_file():
                    path = HELP.parent / "icons" / (SURFACE[item.key][1] + ".svg")
                if path.is_file():
                    image = G.QIcon(str(path))
            if image.isNull():
                image = G.QIcon.fromTheme(Path(item.pixmap).stem)
            if image.isNull() and item.loaded:
                image = Gui.getIcon(item.pixmap) or G.QIcon()
            if image.isNull() and item.bench:
                image = self.benches[item.bench][1]
            self.icons[item.key] = image
        return self.icons[item.key]

    def refresh(self, *_):
        query = self.search.text()
        terms = [normalize(s) for s in query.split()]
        phrase = normalize(query)
        mode = self.filters.checkedId()
        source = (self.data, self.favorites, self.history)[mode]
        items = [self.data[k] for k in source if k in self.data]

        def rank(item):
            return (phrase not in (item.label, item.id_text),
                    phrase not in item.label,
                    not item.label.startswith(phrase),
                    not all(t in item.text for t in terms),
                    item.key not in self.favorites, item.key not in self.history,
                    item.bench != self.active, len(item.label), item.label, item.key)

        if terms:
            items = sorted((i for i in items if all(t in i.text or t in i.description for t in terms)), key=rank)
        elif mode == 0:
            items.sort(key=lambda i: (i.key not in self.favorites, i.key not in self.history,
                                      i.bench != self.active, i.label, i.key))
        self.results.blockSignals(True)
        self.results.verticalScrollBar().blockSignals(True)
        try:
            self.results.clear()
            for item in items:
                row = W.QTreeWidgetItem([item.title, item.group])
                row.setData(0, Qt.UserRole, item.key)
                row.setForeground(1,G.QBrush(G.QColor("#a7c7c2")))
                self.results.addTopLevelItem(row)
            if items:
                self.results.setCurrentItem(self.results.topLevelItem(0))
                self.results.scrollToTop()
        finally:
            self.results.verticalScrollBar().blockSignals(False)
            self.results.blockSignals(False)
        self.fill_icons()
        self.describe()

    def fill_icons(self, *_):
        # Only render the visible rows plus a small scrolling buffer.
        first = max(0, self.results.indexAt(C.QPoint(2,2)).row())
        count = self.results.height()//18+5
        for i in range(first, min(first+count, self.results.topLevelItemCount())):
            row = self.results.topLevelItem(i)
            if row.icon(0).isNull():
                row.setIcon(0,self.icon(self.data[row.data(0,Qt.UserRole)]))

    def current(self):
        row = self.results.currentItem()
        return self.data.get(row.data(0,Qt.UserRole)) if row else None

    def eventFilter(self, obj, event):
        if obj == self.search and event.type() == C.QEvent.KeyPress:
            if event.key() in (Qt.Key_Up,Qt.Key_Down):
                n = self.results.topLevelItemCount()
                if n:
                    i = self.results.indexOfTopLevelItem(self.results.currentItem())
                    self.results.setCurrentItem(self.results.topLevelItem((i+(1 if event.key()==Qt.Key_Down else -1))%n))
                return True
            if event.key() in (Qt.Key_Return, Qt.Key_Enter):
                if not event.isAutoRepeat():
                    self.execute()
                return True
        return super().eventFilter(obj,event)

    def clear_preview(self):
        if self.movie:
            self.movie.stop()
            self.movie = None
        if self.preview is not None:
            self.art.removeWidget(self.preview)
            self.preview.hide()
            self.preview.deleteLater()
            self.preview = None

    def show_preview(self, item):
        icon = self.icon(item)
        animated = self.owner.current("Animated")
        self.preview = movie_widget(item.key) if animated else None
        if self.preview is not None:
            self.movie = self.preview.movie()
        elif animated and item.key in self.lessons:
            self.preview = self.lesson(self, self.lessons[item.key][0], icon)
        else:
            self.preview = W.QLabel()
            self.preview.setAlignment(Qt.AlignCenter)
            self.preview.setFixedHeight(78)
            self.preview.setPixmap(icon.pixmap(48,48))
        self.art.addWidget(self.preview)

    def describe(self, *_):
        self.clear_preview()
        item = self.current()
        self.favorite.setVisible(bool(item))
        if not item:
            self.title.setText("No results")
            self.note.setText("Try another search or select All.")
            self.code.clear()
            self.status.clear()
            self.run_button.setEnabled(False)
            return
        self.title.setText(item.title)
        self.show_preview(item)
        self.note.setText(item.tip or (f"Available through {item.group}." if not item.loaded else item.group))
        self.note.setToolTip(self.note.text())
        self.code.setText(item.key + ("   ·   " + item.shortcut if item.shortcut else ""))
        self.favorite.setText("Remove favorite" if item.key in self.favorites else "Add favorite")
        switch = bool(item.bench and item.bench != self.active)
        allowed = True
        status = "↑ ↓  Select     Enter  Run"
        if switch:
            allowed = self.benches[item.bench][2] and not blocked()
            status = f"Switch to {item.group} and check availability." if allowed else "Finish the active task before switching."
        elif not item.loaded:
            allowed = False
            status = "Command unavailable in this installation."
        elif not Gui.isCommandActive(item.key):
            allowed = False
            status = "Unavailable for the current document or selection."
        elif len(Gui.Command.get(item.key).getAction()) > 1:
            allowed = False
            status = "Choose an individual tool from this group."
        self.run_button.setText("Switch + Run" if switch else "Run")
        self.run_button.setEnabled(allowed)
        self.status.setText(status)

    def toggle(self):
        item = self.current()
        if not item:
            return
        if item.key in self.favorites:
            self.favorites.remove(item.key)
        else:
            self.favorites.insert(0, item.key)
        self.owner.prefs.SetString("PaletteFavorites", ",".join(self.favorites))
        self.refresh()
        for i in range(self.results.topLevelItemCount()):
            row = self.results.topLevelItem(i)
            if row.data(0,Qt.UserRole) == item.key:
                self.results.setCurrentItem(row)
                break
        self.search.setFocus()

    def execute(self, *_):
        item = self.current()
        if not self.isVisible() or not item or not self.run_button.isEnabled():
            return
        self.accept()
        C.QTimer.singleShot(0, lambda: self.dispatch(item))

    def dispatch(self, item, guard=None):
        if not self.running or not self.owner.active() or W.QApplication.activeModalWidget():
            return
        try:
            if item.bench and Gui.activeWorkbench().name() != item.bench:
                if blocked() or not self.workbenches().get(item.bench, (None,None,False))[2]:
                    raise RuntimeError("Finish the current task before changing workbenches.")
                Gui.activateWorkbench(item.bench)
            if item.bench and Gui.activeWorkbench().name() != item.bench:
                raise RuntimeError("Could not activate " + item.group)
            if guard is not None and not guard():
                raise RuntimeError("Selection changed. Select the geometry again.")
            cmd = Gui.Command.get(item.key)
            if not cmd or not cmd.isActive():
                raise RuntimeError("Unavailable for the current document or selection.")
            if len(cmd.getAction()) > 1:
                raise RuntimeError("Select an individual tool from the command group.")
            Gui.runCommand(item.key)
            self.history = ([item.key] + [k for k in self.history if k != item.key])[:15]
            self.owner.prefs.SetString("PaletteHistory", ",".join(self.history))
        except Exception as exc:
            W.QMessageBox.warning(self.owner.window, "Command Palette", f"{item.title}\n{exc}")

    def hideEvent(self, event):
        self.clear_preview()
        super().hideEvent(event)

    def stop(self):
        self.running = False
        self.owner.window.removeAction(self.action)
        self.action.setShortcut(G.QKeySequence())
        self.reject()
        self.deleteLater()
