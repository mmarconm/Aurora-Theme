# -*- coding: utf-8 -*-
"""Compact the docked panels. Run the adjustment again to restore their previous appearance."""
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets


def toggle_compact_sidebar():
    window = Gui.getMainWindow()
    state_key = "_aurora_compact_sidebar"
    restore_actions = getattr(Gui, state_key, None)
    if restore_actions is not None:
        for restore in reversed(restore_actions):
            try:
                restore()
            except RuntimeError:
                pass  # FreeCAD may have recreated the widget.
        delattr(Gui, state_key)
        return

    def name(text):
        return text.replace("&", "").strip().casefold()

    docks = {name(p.windowTitle()): p for p in window.findChildren(QtWidgets.QDockWidget)
               if not p.isFloating()}
    model_dock = docks.get("model") or docks.get(
        QtCore.QCoreApplication.translate("QDockWidget", "Model").strip().casefold()
    )
    tasks_dock = docks.get("tasks") or docks.get(
        QtCore.QCoreApplication.translate("QDockWidget", "Tasks").strip().casefold()
    )
    if model_dock is None or tasks_dock not in window.tabifiedDockWidgets(model_dock):
        QtWidgets.QMessageBox.information(window, "Aurora Theme",
            "Group the Model and Tasks panels into tabs before applying this adjustment.")
        return

    restore_actions = []
    setattr(Gui, state_key, restore_actions)

    def apply_style(widget, rules):
        original = widget.styleSheet()
        restore_actions.append(lambda: widget.setStyleSheet(original))
        widget.setStyleSheet(original + "\n" + rules)

    apply_style(window, """
        QMainWindow::separator:horizontal {
            width: 2px; padding: 0; margin: 0; image: none; background: #f6f7f9;
        }
        QMainWindow::separator:horizontal:hover { background: #adbfcc; }
    """)
    for dock in (model_dock, tasks_dock):
        original = dock.titleBarWidget()
        placeholder = QtWidgets.QWidget(dock)
        placeholder.setFixedHeight(0)
        dock.setTitleBarWidget(placeholder)

        def restore_title_bar(p=dock, previous=original, temporary=placeholder):
            if p.titleBarWidget() == temporary:
                p.setTitleBarWidget(previous)
            temporary.deleteLater()

        restore_actions.append(restore_title_bar)

    for splitter in model_dock.findChildren(QtWidgets.QSplitter):
        if splitter.orientation() == QtCore.Qt.Vertical:
            width = splitter.handleWidth()
            apply_style(splitter, """
                QSplitter::handle:vertical {
                    height: 1px; margin: 0; padding: 0; border: none;
                    border-top: 2px solid #f6f7f9;
                    border-bottom: 2px solid #f6f7f9;
                    image: none; background: #c3cfd7;
                }
                QSplitter::handle:vertical:hover { background: #216c89; }
            """)
            restore_actions.append(lambda d=splitter, w=width: d.setHandleWidth(w))
            splitter.setHandleWidth(5)

    titles = {name(model_dock.windowTitle()), name(tasks_dock.windowTitle())}
    for tab_bar in window.findChildren(QtWidgets.QTabBar):
        if titles.issubset({name(tab_bar.tabText(i)) for i in range(tab_bar.count())}):
            apply_style(tab_bar, """
                QTabBar { background: #f6f7f9; }
                QTabBar::tab:top, QTabBar::tab:bottom {
                    border: 0; margin: 2px 1px; padding: 3px 9px;
                    border-radius: 4px; color: #465461; background: #f6f7f9;
                }
                QTabBar::tab:selected { color: #174d63; background: #dcebf1; }
                QTabBar::tab:top:selected, QTabBar::tab:bottom:selected {
                    border: 0; color: #174d63; background: #dcebf1;
                }
            """)
            break



import FreeCAD as App


def initialize_sidebar(attempt=0):
    prefs = App.ParamGet("User parameter:BaseApp/Preferences/MainWindow")
    style = prefs.GetString("StyleSheet").split("/")[-1]
    if style not in ("Aurora-Theme.qss", "Aurora-Pixel-Dark.qss", "Aurora-Modern.qss"):
        return

    if getattr(Gui, "_aurora_compact_sidebar", None) is not None:
        if getattr(Gui, "_aurora_sidebar_style", None) == style:
            return
        toggle_compact_sidebar()
    if style != "Aurora-Theme.qss":
        return
    window = Gui.getMainWindow()
    docks = {p.windowTitle().replace("&", "").strip().casefold(): p
               for p in window.findChildren(QtWidgets.QDockWidget)}
    model_dock = docks.get("model") or docks.get(
        QtCore.QCoreApplication.translate("QDockWidget", "Model").strip().casefold()
    )
    tasks_dock = docks.get("tasks") or docks.get(
        QtCore.QCoreApplication.translate("QDockWidget", "Tasks").strip().casefold()
    )
    if not window.isVisible() or model_dock is None or tasks_dock is None:
        if attempt < 40:
            QtCore.QTimer.singleShot(500, lambda: initialize_sidebar(attempt + 1))
        else:
            App.Console.PrintWarning("Aurora Theme: the Model and Tasks panels are unavailable.\n")
        return
    for dock in (model_dock, tasks_dock):
        if dock.isFloating():
            dock.setFloating(False)
        if window.dockWidgetArea(dock) != QtCore.Qt.LeftDockWidgetArea:
            window.addDockWidget(QtCore.Qt.LeftDockWidgetArea, dock)
    if tasks_dock not in window.tabifiedDockWidgets(model_dock):
        window.tabifyDockWidget(model_dock, tasks_dock)
    model_dock.show()
    tasks_dock.show()
    model_dock.raise_()
    Gui._aurora_sidebar_style = style
    toggle_compact_sidebar()


QtCore.QTimer.singleShot(400, initialize_sidebar)
