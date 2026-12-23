import runpy
from pathlib import Path
import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtGui, QtCore, QtWidgets

def initialize_aurora_theme():
    prefs = App.ParamGet("User parameter:BaseApp/Preferences/MainWindow")
    styles = {"Aurora-Theme.qss": "Aurora Theme", "Aurora-Pixel-Dark.qss": "Aurora Pixel Dark",
              "Aurora-Modern.qss": "Aurora Modern"}

    def current_pack():
        stylesheet = prefs.GetString("StyleSheet").split("/")[-1]
        return styles.get(stylesheet, prefs.GetString("Theme"))

    pack = current_pack()
    pixel = pack == "Aurora Pixel Dark"

    def is_theme_active():
        return pack in styles.values() and current_pack() == pack

    previous_pixel = getattr(Gui, "_aurora_pixel", None)
    if previous_pixel is not None:
        previous_pixel.stop()
    previous_modern = getattr(Gui, "_aurora_modern", None)
    if previous_modern is not None:
        previous_modern.stop()
    if not is_theme_active():
        return
    theme_directory = Path(App.getUserAppDataDir()) / "Mod" / "Aurora-Theme" / "Aurora Theme"
    if pack == "Aurora Modern":
        modern = theme_directory.parent / pack
        QtCore.QDir.setSearchPaths("auroramodern", [str(modern)])
        controller = runpy.run_path(str(modern / "toolbar.py"))["ModernToolbar"]
        Gui._aurora_modern = controller(is_theme_active)
    QtCore.QDir.setSearchPaths("auroraui", [str(theme_directory)])
    if "Inter" not in QtGui.QFontDatabase().families():
        QtGui.QFontDatabase.addApplicationFont(str(theme_directory / "fonts" / "Inter.ttf"))
    icon_path = str(theme_directory / "icons")
    pixel_directory = theme_directory.parent / "Aurora Pixel Dark"
    pixel_path = str(pixel_directory / "icons")
    search_paths = [p for p in QtGui.QIcon.themeSearchPaths() if p != pixel_path]
    if pixel:
        search_paths.insert(0, pixel_path)
        QtCore.QDir.setSearchPaths("aurorapixeldark", [str(pixel_directory)])
    QtGui.QIcon.setThemeSearchPaths([icon_path] + [p for p in search_paths if p != icon_path])
    QtGui.QIcon.setThemeName("AuroraPixelDark" if pixel else "AuroraTheme")
    icon_files = {p.stem: p for p in (Path(icon_path) / "AuroraTheme" / "scalable").glob("*.svg")}

    if pixel:
        pixel_icon = runpy.run_path(str(pixel_directory / "steel.py"))["icon_for"]
        overrides = Path(pixel_path) / "AuroraPixelDark" / "scalable"
        icon_files.update({p.stem: p for p in overrides.glob("*.svg")})
    cache = {}

    def load_icon(key):
        path = icon_files.get(key)
        if path is None:
            return None
        if key not in cache:
            if pixel and path.parent == overrides:
                icon = pixel_icon(path, steel=settings.current("Icon Palette") == "Steel")
            else:
                icon = QtGui.QIcon(str(path))
            cache[key] = None if icon.pixmap(24, 24).isNull() else icon
        return cache[key]

    def apply_icon(action, icon):
        if icon is not None and action.icon().cacheKey() != icon.cacheKey():
            action.setIcon(icon)

    def fill_submenu_icons(menu, visited):
        if menu in visited:
            return
        visited.add(menu)
        for entry in menu.actions():
            submenu = entry.menu()
            if submenu is None:
                continue
            fill_submenu_icons(submenu, visited)
            if not entry.icon().isNull() and not entry.property("auroraGeneratedIcon"):
                continue
            for child in submenu.actions():
                if child.isVisible() and not child.isSeparator() and not child.icon().isNull():
                    entry.setProperty("auroraGeneratedIcon", True)
                    entry.setIcon(child.icon())
                    break

    def refresh_opening_menu(menu):
        if is_theme_active():
            fill_submenu_icons(menu, set())

    inspection_icons = {
        "Materials_InspectAppearance": "inspect_pipette",
        "Materials_InspectMaterial": "Material",
    }

    def update_workbench_tabs(actions, window):
        # FreeCAD copies the activation action's icon when constructing each tab.
        workbenches = Gui.listWorkbenches()
        by_key = {}
        by_label = {}
        for action in actions:
            name = action.objectName()
            resource = getattr(workbenches.get(name), "Icon", "")
            icon = load_icon(Path(resource).stem) if isinstance(resource, str) else None
            if icon is None:
                icon = load_icon(name)
            if icon is None:
                continue
            if not action.icon().isNull():
                by_key[action.icon().cacheKey()] = icon
            by_label[action.text()] = icon
            apply_icon(action, icon)
        for selector in window.findChildren(QtWidgets.QWidget, "WbTabBar"):
            for bar in selector.findChildren(QtWidgets.QTabBar):
                for index in range(bar.count()):
                    current = bar.tabIcon(index)
                    if current.isNull():  # Respect text-only mode.
                        continue
                    icon = by_key.get(current.cacheKey()) or by_label.get(bar.tabText(index))
                    if icon is not None and icon.cacheKey() != current.cacheKey():
                        bar.setTabIcon(index, icon)

    # The built-in Part bars contain several command families in a single row.
    section_starts = {
        "Solids": {"Part_Primitives"},
        "Part Tools": {"Part_Mirror", "Part_Fillet", "Part_MakeFace", "Part_Section"},
        "Boolean Tools": {"Part_CompJoinFeatures", "Part_CheckGeometry"},
    }

    def group_toolbar(toolbar):
        starts = section_starts.get(toolbar.objectName())
        if not starts:
            return
        previous = None
        for action in toolbar.actions():
            if action.objectName() in starts and previous and not previous.isSeparator():
                toolbar.insertSeparator(action)
            previous = action

    def update_command_icons():
        if not is_theme_active():
            return
        window = Gui.getMainWindow()
        groups = {}
        for name in Gui.Command.listAll():
            command = Gui.Command.get(name)
            if not command:
                continue
            try:
                actions = command.getAction()
                resource = command.getInfo().get("pixmap") or name
            except (RuntimeError, TypeError, ValueError):
                continue
            if name == "Std_Workbench":
                update_workbench_tabs(actions, window)
            elif len(actions) == 1:
                icon = load_icon(Path(resource).stem) or load_icon(name)
                if icon is None and actions[0].icon().isNull():
                    icon = load_icon(inspection_icons.get(name))
                apply_icon(actions[0], icon)
            elif actions:
                # Each child can represent a different operation or a separator.
                for child in actions:
                    apply_icon(child, load_icon(child.objectName()) or load_icon(child.whatsThis()))
                groups[name] = actions

        for entry in window.menuBar().actions():
            menu = entry.menu()
            if menu is not None and not menu.property("auroraMenuIconsConnected"):
                menu.aboutToShow.connect(lambda menu=menu: Gui._aurora_refresh_menu(menu))
                menu.setProperty("auroraMenuIconsConnected", True)

        # Split buttons have a separate parent action and remember the last tool.
        for toolbar in window.findChildren(QtWidgets.QToolBar):
            if pack != "Aurora Modern":
                group_toolbar(toolbar)
            for parent in toolbar.actions():
                children = groups.get(parent.objectName())
                if not children or parent.parent() is None:
                    continue
                index = parent.parent().property("defaultAction")
                if isinstance(index, int) and 0 <= index < len(children):
                    child = children[index]
                    if not child.isSeparator() and not child.icon().isNull():
                        apply_icon(parent, child.icon())

    def schedule_icon_update(*args):
        QtCore.QTimer.singleShot(0, update_command_icons)

    if pixel:
        def refresh_palette():
            cache.clear()
            schedule_icon_update()

        controller = runpy.run_path(str(pixel_directory / "settings.py"))["PixelSettings"]
        settings = controller(is_theme_active, refresh_palette)
        Gui._aurora_pixel = settings

    Gui._aurora_refresh_menu = refresh_opening_menu
    previous = getattr(Gui, "_aurora_schedule_icon_update", None)
    if previous is not None:
        Gui.getMainWindow().workbenchActivated.disconnect(previous)
    Gui.getMainWindow().workbenchActivated.connect(schedule_icon_update)
    Gui._aurora_schedule_icon_update = schedule_icon_update
    schedule_icon_update()
    runpy.run_path(str(theme_directory / "sidebar.py"))

initialize_aurora_theme()
