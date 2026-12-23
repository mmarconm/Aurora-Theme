"""An optional page inside FreeCAD's native Start view."""
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from zlib import error as CompressionError

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets as W

Qt = QtCore.Qt
ROOT = Path(__file__).parent


def thumbnail(path):
    # Only read the embedded preview. Never load a model to render its tile.
    try:
        with ZipFile(path) as archive:
            with archive.open("thumbnails/Thumbnail.png") as stream:
                data = stream.read(2097153)
        if len(data) <= 2097152 and data.startswith(b"\x89PNG\r\n\x1a\n"):
            if all(0 < int.from_bytes(data[i:i+4], "big") <= 2048 for i in (16, 20)):
                pix = QtGui.QPixmap()
                if pix.loadFromData(data, "PNG"):
                    return QtGui.QIcon(pix)
    except (OSError, KeyError, BadZipFile, RuntimeError, ValueError, EOFError, CompressionError):
        pass
    return QtGui.QIcon(str(ROOT / "icons/AuroraPixelDark/scalable/PartDesign_Body.svg"))


class Banner(W.QWidget):
    def __init__(self):
        super().__init__()
        self.art = QtGui.QPixmap(str(ROOT / "workshop.png"))
        self.setMinimumHeight(125)
        self.setSizePolicy(W.QSizePolicy.Expanding, W.QSizePolicy.Expanding)
        self.setAccessibleName("Workshop under the northern lights")

    def paintEvent(self, event):
        if self.art.isNull():
            return
        painter = QtGui.QPainter(self)
        size = self.art.size().scaled(self.size(), Qt.KeepAspectRatio)
        target = QtCore.QRect(QtCore.QPoint(), size)
        target.moveCenter(self.rect().center())
        painter.drawPixmap(target, self.art)
        painter.setPen(QtGui.QColor("#59626b"))
        painter.drawRect(target.adjusted(0, 0, -1, -1))
        painter.end()


class Welcome(W.QScrollArea):
    def __init__(self, stack, settings):
        super().__init__(stack)
        self.setObjectName("AuroraHome")
        self.setWidgetResizable(True)
        content = W.QWidget()
        content.setObjectName("AuroraCanvas")
        self.setWidget(content)
        outer = W.QHBoxLayout(content)
        panel = W.QWidget()
        panel.setMaximumWidth(980)
        outer.addWidget(panel)
        layout = W.QVBoxLayout(panel)
        layout.setSpacing(12)
        layout.addStretch()
        self.banner = Banner()
        layout.addWidget(self.banner)
        buttons = W.QHBoxLayout()
        layout.addLayout(buttons)
        self.logo = W.QLabel()
        self.logo.setPixmap(QtGui.QIcon(str(ROOT / "aurora.svg")).pixmap(44, 32))
        buttons.addWidget(self.logo)
        self.brand = W.QLabel("Aurora Pixel")
        self.brand.setObjectName("AuroraBrand")
        buttons.addWidget(self.brand)
        buttons.addStretch()
        for title, command, icon in (("New document", "Std_New", "document-new"),
                                     ("Open file", "Std_Open", "document-open")):
            btn = W.QPushButton(QtGui.QIcon.fromTheme(icon), title)
            btn.clicked.connect(lambda checked=False, cmd=command: Gui.runCommand(cmd))
            buttons.addWidget(btn)
        row = W.QHBoxLayout()
        layout.addLayout(row)
        label = W.QLabel("Recent files")
        label.setObjectName("AuroraHeading")
        row.addWidget(label)
        row.addStretch()
        for title, slot in (("Aurora Settings", settings), ("FreeCAD Start", self.show_native)):
            btn = W.QPushButton(title)
            btn.clicked.connect(slot)
            row.addWidget(btn)
        self.tiles = W.QHBoxLayout()
        layout.addLayout(self.tiles)
        layout.addStretch()
        self.paths = None
        self.scroll = panel
        stack.addWidget(self)

    def show_native(self):
        self.parentWidget().setCurrentIndex(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "brand"):
            self.brand.setVisible(self.viewport().width() > 570)
            self.logo.setVisible(self.viewport().width() > 475)
            width = min(1020, max(440, int((self.viewport().height() - 230) * 2.5)))
            self.scroll.setFixedWidth(min(width, max(410, self.viewport().width()-20)))
            self.banner.setFixedHeight(round((self.scroll.width()-18) * 0.4))

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()

    def refresh(self, force=False):
        prefs = App.ParamGet("User parameter:BaseApp/Preferences/RecentFiles")
        paths = []
        for i in range(min(30, prefs.GetInt("RecentFiles", 10))):
            path = Path(prefs.GetString("MRU" + str(i)))
            if path.suffix.lower() != ".fcstd" or path in paths or not path.is_absolute():
                continue
            paths.append(path)
            if len(paths) == 3:
                break
        if not force and self.paths == paths:
            return
        self.paths = paths
        while self.tiles.count():
            widget = self.tiles.takeAt(0).widget()
            if widget:
                widget.hide()
                widget.deleteLater()
        if not paths:
            self.tiles.addWidget(W.QLabel("Recently opened FreeCAD documents will appear here."))
            return
        for path in paths:
            tile = W.QToolButton()
            tile.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            tile.setSizePolicy(W.QSizePolicy.Ignored, W.QSizePolicy.Fixed)
            tile.setText(tile.fontMetrics().elidedText(path.name, Qt.ElideMiddle, 136).replace("&", "&&"))
            tile.setToolTip(str(path))
            tile.setIconSize(QtCore.QSize(92, 72))
            tile.setIcon(thumbnail(path))
            tile.clicked.connect(lambda checked=False, file=path: self.open_file(file))
            self.tiles.addWidget(tile, 1)
        if len(paths) < 3:
            self.tiles.addStretch(3 - len(paths))

    def open_file(self, path):
        try:
            Gui.loadFile(str(path))
        except Exception as exc:
            W.QMessageBox.warning(self, "Open file", str(exc))


class StartPage(QtCore.QObject):
    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.window = owner.window
        self.area = self.window.findChild(W.QMdiArea)
        if self.area:
            self.area.subWindowActivated.connect(self.schedule)
        self.force = False
        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.reopen)
        self.schedule()

    def schedule(self, *args):
        self.timer.start(0)

    def open(self):
        if "Start_Start" in Gui.Command.listAll():
            Gui.runCommand("Start_Start")
        self.force = True
        self.schedule()

    def reopen(self):
        self.attach(self.force)
        self.force = False

    def attach(self, force=False):
        if not self.owner.active() or not self.area:
            return
        for sub in self.area.subWindowList():
            view = sub.widget()
            if not view or view.objectName() != "StartView":
                continue
            stack = view.findChild(W.QStackedWidget)
            if not stack:
                continue
            page = stack.findChild(W.QScrollArea, "AuroraHome")
            if page and stack.currentWidget() == page:
                if sub == self.area.activeSubWindow():
                    page.refresh(force)
                continue
            if stack.currentIndex() != 0:
                continue
            if page is None:
                page = Welcome(stack, self.owner.configure)
                stack.setCurrentWidget(page)
            elif force:
                stack.setCurrentWidget(page)

    def stop(self):
        self.timer.stop()
        if self.area:
            self.area.subWindowActivated.disconnect(self.schedule)
        for page in self.window.findChildren(W.QScrollArea, "AuroraHome"):
            stack = page.parentWidget()
            if not isinstance(stack, W.QStackedWidget):
                continue
            page.setObjectName("RetiredAuroraHome")
            if stack.currentWidget() == page:
                page.show_native()
            stack.removeWidget(page)
            page.deleteLater()
