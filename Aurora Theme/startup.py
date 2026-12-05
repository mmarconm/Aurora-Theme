import runpy
from pathlib import Path
import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtGui, QtCore

def initialize_aurora_theme():
    prefs = App.ParamGet("User parameter:BaseApp/Preferences/MainWindow")
    def is_theme_active():
        return (prefs.GetString("Theme") == "Aurora Theme"
                or prefs.GetString("StyleSheet").split("/")[-1] == "Aurora-Theme.qss")
    if not is_theme_active():
        return
    theme_directory = Path(App.getUserAppDataDir()) / "Mod" / "Aurora-Theme" / "Aurora Theme"
    icon_path = str(theme_directory / "icons")
    search_paths = list(QtGui.QIcon.themeSearchPaths())
    QtGui.QIcon.setThemeSearchPaths([icon_path] + [p for p in search_paths if p != icon_path])
    QtGui.QIcon.setThemeName("AuroraTheme")
    icon_files = {p.stem: p for p in (Path(icon_path) / "AuroraTheme" / "scalable").glob("*.svg")}

    cache = {}

    def update_command_icons():
        if not is_theme_active():
            return
        for name in Gui.Command.listAll():
            command = Gui.Command.get(name)
            if not command:
                continue
            try:
                resource = command.getInfo().get("pixmap") or name
            except (RuntimeError, TypeError, ValueError):
                continue
            icon_file = icon_files.get(Path(resource).stem) or icon_files.get(name)
            if not icon_file:
                continue
            try:
                actions = command.getAction()
            except (RuntimeError, TypeError):
                continue
            if len(actions) == 1:
                if icon_file not in cache:
                    icon = QtGui.QIcon(str(icon_file))
                    cache[icon_file] = None if icon.pixmap(24, 24).isNull() else icon
                icon = cache[icon_file]
                if icon is not None and actions[0].icon().cacheKey() != icon.cacheKey():
                    actions[0].setIcon(icon)

    def schedule_icon_update(*args):
        QtCore.QTimer.singleShot(0, update_command_icons)

    if not hasattr(Gui, "_aurora_schedule_icon_update"):
        Gui.getMainWindow().workbenchActivated.connect(schedule_icon_update)
        Gui._aurora_schedule_icon_update = schedule_icon_update
    schedule_icon_update()
    runpy.run_path(str(theme_directory / "sidebar.py"))

initialize_aurora_theme()
