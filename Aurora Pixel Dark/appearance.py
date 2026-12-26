"""Pixel Dark preferences and reversible main-window styling."""
from PySide import QtGui

ACCENTS = {"Mint": "#7CDBBC", "Ocean": "#64B5F6", "Lavender": "#B39DDB",
           "Copper": "#FFB074", "Coral": "#FF8585", "Sakura": "#F498C1"}
DENSITIES = {"Compact": -1, "Normal": 0, "Comfortable": 2}
BORDERS = ("Pixel", "Soft", "Flat")
OPTIONS = {"Accent": ACCENTS, "Density": DENSITIES, "Borders": BORDERS}
DEFAULTS = {"Accent": "Mint", "Density": "Normal", "Borders": "Pixel"}


def colors(accent):
    color = ACCENTS[accent]
    rgb = QtGui.QColor(color).getRgb()[:3]
    shade = QtGui.QColor(*(round(20 + .25 * c) for c in rgb)).name()
    return color, shade


def keys(selector, values):
    delta = DENSITIES[values["Density"]]
    style = values["Borders"]
    color, shade = colors(values["Accent"])
    if style == "Pixel":
        base = "border: 4px solid transparent; border-image: url(aurorapixeldark:key-idle.svg) 4 4 4 4 stretch stretch;"
        padding = max(0, delta)
        hover = "border-image: url(aurorapixeldark:key-hover.svg) 4 4 4 4 stretch stretch;"
        disabled = "border-image: url(aurorapixeldark:key-disabled.svg) 4 4 4 4 stretch stretch;"
    else:
        base = ("border: 1px solid #535960; border-radius: 5px; background: #292b30;"
                if style == "Soft" else "border: 1px solid transparent; background: transparent;")
        base += "border-image: none;"
        padding = 3 + delta
        hover = "background: #444950;"
        disabled = "background: #303135; border-color: transparent;"
    if style == "Pixel" and values["Accent"] == "Mint":
        return f"""
        {selector} {{ {base} padding: {padding}px; margin: 0; }}
        {selector}:checked {{ border-image: url(aurorapixeldark:key-pressed.svg) 4 4 4 4 stretch stretch; }}
        """
    active_padding = padding + (3 if style == "Pixel" else 0)
    return f"""
    {selector} {{ {base} padding: {padding}px; margin: 0; }}
    {selector}[popupMode="1"] {{ padding-right: {padding + 10}px; }}
    {selector}:hover {{ {hover} }}
    {selector}:checked, {selector}:pressed, {selector}:focus {{
        border-image: none; border: 1px solid {color}; background: {shade};
        padding: {active_padding}px;
    }}
    {selector}[popupMode="1"]:checked, {selector}[popupMode="1"]:pressed,
    {selector}[popupMode="1"]:focus {{ padding-right: {active_padding + 10}px; }}
    {selector}:disabled {{ {disabled} }}
    """


def highlights(accent):
    color, shade = colors(accent)
    return f"""
    QWidget {{ selection-background-color: {shade}; }}
    QAbstractItemView::item:selected, Gui--TreeWidget::item:selected,
    Gui--PropertyEditor--PropertyEditor::item:selected, #AuroraPalette QTreeWidget::item:selected,
    QMenu::item:selected:enabled, QMenuBar::item:selected {{ background: {shade}; color: white; }}
    QTabBar::tab:selected, QWidget#WbTabBar QTabBar::tab:selected, QTabBar#WbTabBar::tab:selected {{
        background: {shade}; border-bottom: 2px solid {color}; color: white;
    }}
    QLineEdit:focus, QComboBox:focus, QAbstractSpinBox:focus, QAbstractItemView:focus,
    QPushButton:focus, QDialogButtonBox QPushButton:focus, QCheckBox::indicator:focus,
    QRadioButton::indicator:focus, #AuroraPalette QPushButton:focus {{ border-color: {color}; }}
    QCheckBox::indicator:checked, QRadioButton::indicator:checked,
    QSplitter::handle:hover, QMainWindow::separator:hover {{ background: {color}; border-color: {shade}; }}
    QPushButton:checked, QPushButton:pressed, #AuroraCanvas QPushButton:hover,
    #AuroraContext QToolButton:hover:enabled, #AuroraSettings QPushButton:hover,
    #AuroraSettings QPushButton:focus {{ background: {shade}; border-color: {color}; }}
    #AuroraSettings QPushButton:checked, #AuroraSettings QPushButton:default,
    #AuroraPalette QPushButton:checked, #AuroraPalette QPushButton:default:enabled {{
        background: {color}; border-color: {color}; color: #13171c;
    }}
    #AuroraSettings QPushButton:default:hover {{ background: {QtGui.QColor(color).lighter(112).name()}; }}
    """


def stylesheet(values):
    delta = DENSITIES[values["Density"]]
    color, shade = colors(values["Accent"])
    rules = f"""
    QMainWindow > QTabBar::tab:selected, QTabWidget#propertyTab QTabBar::tab:selected {{
        background: #292b30; color: white; border: none; border-bottom: 2px solid {color};
    }}
    QDockWidget#Model Gui--TreeWidget Gui--ExpLineEdit {{
        border: 1px solid {color}; selection-background-color: {shade}; selection-color: white;
    }}
    Gui--DockWnd--SelectionView QLineEdit:focus {{ border-color: {color}; }}
    #Tasks QToolButton#AuroraPin:checked {{ color: {color}; }}
    """
    if values["Accent"] != "Mint":
        rules += highlights(values["Accent"])
    if values["Borders"] != "Pixel" or values["Accent"] != "Mint":
        rules += keys("QToolBar QToolButton", values)
    elif delta > 0:
        rules += "QToolBar QToolButton { padding: 2px; } QToolBar QToolButton[popupMode='1'] { padding-right: 12px; }"
    if delta:
        rules += f"""
        QToolBar {{ padding: {2 + delta}px; }}
        QMenuBar::item, QTabBar::tab {{ padding: {4 + delta}px {8 + 2*delta}px; }}
        QMenu::item {{ padding: {5 + delta}px 26px {5 + delta}px 8px; }}
        QToolBar::separator:horizontal {{ margin: 2px {6 + 2*delta}px; }}
        QToolBar::separator:vertical {{ margin: {6 + 2*delta}px 2px; }}
        """
    return rules


class WindowStyle:
    def __init__(self, window):
        self.window = window
        self.layer = ""

    def update(self, values=None):
        rules = stylesheet(values) if values else ""
        current = self.window.styleSheet()
        if self.layer == rules and rules in current:
            return
        base = current.replace(self.layer, "", 1) if self.layer else current
        self.layer = rules
        if base + rules != current:
            self.window.setStyleSheet(base + rules)
