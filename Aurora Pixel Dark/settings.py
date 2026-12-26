"""Session UI for the Pixel pack. FreeCAD owns the global icon size."""
from pathlib import Path
import runpy

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

ROOT = Path(__file__).parent
FONTS = {"Pixelify Sans": "pixelifysans.ttf", "Jersey 10": "jersey10.ttf"}
SMART = runpy.run_path(str(ROOT / "smart_pie.py"))
PIE = runpy.run_path(str(ROOT / "pie_menu.py"))
PALETTE = runpy.run_path(str(ROOT / "command_palette.py"))
CONTEXT = runpy.run_path(str(ROOT / "context_toolbar.py"))
STYLE = runpy.run_path(str(ROOT / "appearance.py"))
DEFAULTS = {**STYLE["DEFAULTS"], **CONTEXT["DEFAULTS"], **PIE["DEFAULTS"], "PaletteShortcut": PALETTE["SHORTCUTS"][0],
            "Icon Size": 20, "Typography": "Inter", "Icon Palette": "Steel", "Animated": True}


class DimensionEditors(QtCore.QObject):
    """Repair collapsed no-button quantity editors in the 3D view only."""

    def __init__(self, owner):
        super().__init__(owner)
        self.pending = set()
        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.fit)
        QtWidgets.QApplication.instance().installEventFilter(self)

    def eventFilter(self, obj, event):
        if (event.type() in (QtCore.QEvent.Show, QtCore.QEvent.Resize, QtCore.QEvent.PaletteChange)
                and isinstance(obj, QtWidgets.QLineEdit) and obj.objectName() == "qt_spinbox_lineedit"):
            box = obj.parentWidget()
            if (box and box.inherits("Gui::QuantitySpinBox")
                    and box.buttonSymbols() == QtWidgets.QAbstractSpinBox.NoButtons
                    and box.parentWidget() and box.parentWidget().parentWidget()
                    and box.parentWidget().parentWidget().inherits("Gui::View3DInventor")):
                self.pending.add(obj)
                if not self.timer.isActive():
                    self.timer.start(0)
        return False

    def fit(self):
        pending, self.pending = self.pending, set()
        for edit in pending:
            try:
                box = edit.parentWidget()
                if not box or not edit.isVisible():
                    continue
                # Qt can reset the internal edit to one pixel on each unit/width change.
                if edit.width() < box.width() - 8:
                    edit.setGeometry(box.rect().adjusted(2, 1, -2, -1))
                palette = edit.palette()
                role = QtGui.QPalette.Text
                if palette.color(role).lightness() < 110:
                    palette.setColor(role, QtGui.QColor("#f5f7fa"))
                    edit.setPalette(palette)
            except RuntimeError:
                # The drawing command may have ended before the queued update.
                continue

    def stop(self):
        QtWidgets.QApplication.instance().removeEventFilter(self)
        self.timer.stop()
        self.pending.clear()



class PixelSettings(QtCore.QObject):
    def __init__(self, active, refresh_icons):
        self.window = Gui.getMainWindow()
        super().__init__(self.window)
        self.active = active
        self.style_layer = STYLE["WindowStyle"](self.window)
        self.refresh_icons = refresh_icons
        self.general = App.ParamGet("User parameter:BaseApp/Preferences/General")
        self.prefs = App.ParamGet("User parameter:BaseApp/Preferences/AuroraPixel")
        self.menu = QtWidgets.QMenu("Aurora", self.window)
        self.menu.setObjectName("AuroraPixelMenu")
        self.dimensions = DimensionEditors(self)
        self.items = {}
        self.dialog = None
        self.menu.addAction("Aurora Settings…").triggered.connect(self.configure)
        self.home = runpy.run_path(str(ROOT / "welcome.py"))["StartPage"](self)
        self.menu.addAction("Aurora Start").triggered.connect(self.home.open)
        self.panels = runpy.run_path(str(ROOT / "panels.py"))["Panels"](self)
        self.smart_tree = runpy.run_path(str(ROOT / "smart_tree.py"))["SmartTree"](self, PALETTE["blocked"])
        self.menu.addSeparator()
        previews = runpy.run_path(str(ROOT / "previews.py"))
        self.tips = previews["Previews"](self)
        self.pie = PIE["PieMenu"](self, SMART, CONTEXT, PALETTE)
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
        value = self.prefs.GetString(field, DEFAULTS[key])
        if key in STYLE["OPTIONS"] and value not in STYLE["OPTIONS"][key]:
            return DEFAULTS[key]
        return value

    def accent_colors(self):
        return STYLE["colors"](self.current("Accent"))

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
        if "Accent" in changes:
            self.smart_tree.schedule()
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
        for name in ("Model", "Tasks", "Selection view"):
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
        self.style_layer.update({k: self.current(k) for k in STYLE["DEFAULTS"]})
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
        self.dimensions.stop()
        self.panels.stop()
        self.smart_tree.stop()
        self.context_bar.stop()
        self.palette.stop()
        self.pie.stop()
        self.tips.stop()
        self.home.stop()
        if self.dialog is not None:
            self.dialog.close()
            self.dialog.deleteLater()
        self.window.removeEventFilter(self)
        self.style_layer.update()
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
        self.setMinimumWidth(638)
        self.setWindowModality(QtCore.Qt.WindowModal)
        outer = QtWidgets.QVBoxLayout(self)
        outer.setContentsMargins(14, 14, 14, 14)
        body = QtWidgets.QHBoxLayout()
        outer.addLayout(body)
        self.nav = QtWidgets.QListWidget()
        self.nav.setObjectName("SettingsNav")
        self.nav.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.pages = QtWidgets.QStackedWidget()
        body.addWidget(self.nav)
        body.addWidget(self.pages, 1)
        appearance = QtWidgets.QWidget()
        self.pie = PIE["PieOptions"]()
        self.context_bar = CONTEXT["Options"]()
        for title, page in (("Appearance", appearance), ("Pie Menu", self.pie),
                            ("Contextual Toolbar", self.context_bar)):
            self.nav.addItem(title)
            self.pages.addWidget(page)
        self.nav.setFixedWidth(self.nav.fontMetrics().horizontalAdvance("Contextual Toolbar") + 40)
        self.nav.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.nav.setCurrentRow(0)
        layout = QtWidgets.QVBoxLayout(appearance)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        self.caption = QtWidgets.QLabel()
        layout.addWidget(self.caption)
        self.strip = QtWidgets.QFrame()
        self.strip.setObjectName("SampleStrip")
        strip = QtWidgets.QHBoxLayout(self.strip)
        strip.setSpacing(0)
        self.sample = []
        for name in ("AdditiveBox", "Pad", "Fillet", "AdditivePipe", "Pocket"):
            button = QtWidgets.QToolButton()
            button.setFocusPolicy(QtCore.Qt.NoFocus)
            button.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
            button.setCheckable(True)
            button.setChecked(name == "Pad")
            strip.addWidget(button)
            self.sample.append((button, ROOT / "icons/AuroraPixelDark/scalable" / ("PartDesign_" + name + ".svg")))
        strip.addStretch()
        self.accent_label = QtWidgets.QLabel()
        strip.addWidget(self.accent_label)
        layout.addWidget(self.strip)
        form = QtWidgets.QFormLayout()
        form.setSpacing(10)
        form.setFieldGrowthPolicy(QtWidgets.QFormLayout.AllNonFixedFieldsGrow)
        layout.addLayout(form)
        swatches = QtWidgets.QHBoxLayout()
        self.accents = QtWidgets.QButtonGroup(self)
        for name, color in STYLE["ACCENTS"].items():
            button = QtWidgets.QPushButton()
            button.setObjectName("Swatch")
            button.setAccessibleName(name)
            button.setToolTip(f"{name}  {color}")
            button.setAutoDefault(False)
            button.setCheckable(True)
            button.setFixedSize(34, 28)
            button.setStyleSheet(f"""
                QPushButton#Swatch {{ background: {color}; border: 4px solid #2c2c30; padding: 0; }}
                QPushButton#Swatch:hover, QPushButton#Swatch:focus {{ border-color: #81868c; }}
                QPushButton#Swatch:checked {{ border: 2px solid white; color: #12161b; }}
            """)
            button.toggled.connect(lambda on, b=button: b.setText("✓" if on else ""))
            self.accents.addButton(button)
            swatches.addWidget(button)
        swatches.addStretch()
        form.addRow("Accent", swatches)
        self.density = QtWidgets.QComboBox()
        self.density.addItems(list(STYLE["DENSITIES"]))
        form.addRow("Density", self.density)
        self.borders = QtWidgets.QComboBox()
        self.borders.addItems(list(STYLE["BORDERS"]))
        form.addRow("Toolbar borders", self.borders)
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
        layout.addStretch()
        self.accents.buttonClicked.connect(self.preview)
        self.density.currentTextChanged.connect(self.preview)
        self.borders.currentTextChanged.connect(self.preview)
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
        self.loading = True
        for button in self.accents.buttons():
            if button.accessibleName() == values["Accent"]:
                button.setChecked(True)
        self.density.setCurrentText(values["Density"])
        self.borders.setCurrentText(values["Borders"])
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
        self.loading = False
        self.preview()

    def appearance(self):
        return {"Accent": self.accents.checkedButton().accessibleName(),
                "Density": self.density.currentText(), "Borders": self.borders.currentText()}

    def preview(self, *args):
        if self.loading:
            return
        values = self.appearance()
        accent = values["Accent"]
        color, shade = STYLE["colors"](accent)
        self.caption.setText("Part Design   ·   Preview")
        self.accent_label.setText(accent)
        self.accent_label.setStyleSheet(f"color: {color}; font-weight: bold;")
        self.setStyleSheet(STYLE["highlights"](accent) + f"""
            QListWidget#SettingsNav {{ background: #202124; border: none; }}
            QListWidget#SettingsNav::item {{ padding: 10px 8px; border-left: 3px solid transparent; }}
            QListWidget#SettingsNav::item:hover {{ background: #33373c; }}
            QListWidget#SettingsNav::item:selected {{ border-left-color: {color}; background: {shade}; }}
            QFrame#SampleStrip {{ background: #333333; border-bottom: 2px solid {color}; }}
        """ + STYLE["keys"]("#SampleStrip QToolButton", values))
        margin = 6 + STYLE["DENSITIES"][values["Density"]]
        self.strip.layout().setContentsMargins(margin, margin, margin, margin)
        family = self.typeface.currentText()
        px = {"Pixelify Sans": 17, "Jersey 10": 18}.get(family, 13)
        self.caption.setStyleSheet(f'font-family: "{family}"; font-size: {px}px;')
        size = self.sizes.checkedId()
        if size < 0:
            size = min(48, self.owner.current("Icon Size"))
        for button, path in self.sample:
            icon = self.steel(path) if self.steel_button.isChecked() else QtGui.QIcon(str(path))
            button.setIconSize(QtCore.QSize(size, size))
            button.setIcon(icon)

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
        changes = {**self.appearance(), **pie, **context, "PaletteShortcut": shortcut, "Typography": self.typeface.currentText(),
                   "Icon Palette": "Steel" if self.steel_button.isChecked() else "Original",
                   "Animated": self.animated.isChecked()}
        if self.sizes.checkedId() > 0:
            changes["Icon Size"] = self.sizes.checkedId()
        self.owner.apply({k: v for k, v in changes.items() if v != self.owner.current(k)})
        self.accept()
