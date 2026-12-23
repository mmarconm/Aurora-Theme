"""Virtual groups. No writes to model objects or dependency links."""
from PySide import QtCore as C, QtGui as G

GROUPS = ("Sketches", "Curves", "Surfaces", "Shells", "Solids", "Offsets",
          "Boolean Operations", "Features", "Bodies", "Containers", "References", "Other")
GLYPHS = {
    "Sketches": ("#ffc48d", "....# ...## ..##. .##.. #...."),
    "Curves": ("#86d8c3", "...## ..#.. ..#.. .#... #...."),
    "Surfaces": ("#90c9f7", "...## .#### ##### ####. ##..."),
    "Shells": ("#b7a8f3", "##### #...# #...# #...# #####"),
    "Solids": ("#9dccdf", ".###. ##### ##### ##### .###."),
    "Offsets": ("#72e0cd", "..### .#... #.### ..#.. .#..."),
    "Boolean Operations": ("#ffab87", "###.. #.#.. ##### ..#.# ..###"),
    "Features": ("#e9bb85", "..#.. .###. ##### .###. ..#.."),
    "Bodies": ("#9ac7f7", "..##. ..##. ####. ####. ####."),
    "Containers": ("#eac299", "##... ##### #...# #...# #####"),
    "References": ("#ceafed", "..#.. ..#.. ##### ..#.. ..#.."),
    "Errors": ("#ff8585", "..#.. ..#.. ..#.. ..... ..#.."),
    "Visible": ("#89dabc", "..... .###. #.#.# .###. ....."),
    "Hidden": ("#acb2bf", "....# .###. #.#.# .###. #...."),
    "Favorites": ("#ffce81", "..#.. ##### .###. .###. #...#"),
}


def folder(name, accent):
    color, mark = GLYPHS.get(name, (accent, "..... ..... #.#.# ..... ....."))
    image = G.QPixmap(18, 18)
    image.fill(C.Qt.transparent)
    p = G.QPainter(image)
    try:
        for x, y, width, height, fill in (
                (1, 2, 7, 4, "#141619"), (0, 4, 18, 12, "#141619"),
                (2, 3, 5, 3, color), (1, 5, 16, 10, color),
                (2, 6, 14, 8, "#30343c"), (2, 6, 14, 1, "#535961")):
            p.fillRect(x, y, width, height, G.QColor(fill))
        for y, line in enumerate(mark.split()):
            for x, dot in enumerate(line):
                if dot == "#":
                    p.fillRect(6+x, 8+y, 1, 1, G.QColor(color))
    finally:
        p.end()
    return G.QIcon(image)


def classify(obj):
    family, _, kind = obj.TypeId.partition("::")
    proxy = getattr(obj, "Proxy", None)
    module = type(proxy).__module__.split(".")[0] if proxy is not None else ""
    source = {"draftobjects": "Draft", "freecad": "Extension"}.get(module.lower(), family)
    if source == "App" or (source == "Part" and kind in ("Feature", "FeaturePython")):
        source = "Other"
    base = obj.Name.rstrip("0123456789")
    if family == "Part" and kind == "Feature" and base in (
            "SurfaceOffset", "CappedOffset", "OffsetCurves", "OffsetSkin",
            "StitchedShell", "SurfaceSolid", "ExtendedCutter"):
        source = "Surface Offset"
    token = (kind + " " + base).lower()
    if obj.isDerivedFrom("Sketcher::SketchObject"):
        category = "Sketches"
    elif kind == "Body":
        category = "Bodies"
    elif kind in ("Cut", "Fuse", "MultiFuse", "Common", "MultiCommon", "Boolean", "Section"):
        category = "Boolean Operations"
    elif "offset" in token:
        category = "Offsets"
    elif kind in ("Origin", "Line", "Plane", "CoordinateSystem", "Point") and family in ("App", "PartDesign"):
        category = "References"
    elif kind in ("Part", "DocumentObjectGroup", "DocumentObjectGroupPython", "Link", "LinkGroup"):
        category = "Containers"
    elif family == "Surface" and "curve" not in token:
        category = "Surfaces"
    elif "curve" in token or "spline" in token:
        category = "Curves"
    elif family == "PartDesign" or kind in ("Extrusion", "Revolution", "Loft", "Sweep", "Fillet", "Chamfer"):
        category = "Features"
    else:
        shape = getattr(obj, "Shape", None)
        topology = shape.ShapeType if shape is not None and not shape.isNull() else ""
        category = {"Edge": "Curves", "Wire": "Curves", "Face": "Surfaces", "Shell": "Shells",
                    "Solid": "Solids", "CompSolid": "Solids"}.get(topology, "Other")
    return category, source


def status(obj):
    state = obj.State
    if "Invalid" in state or "Error" in state:
        return "Errors"
    if "Touched" in state or "Recompute" in state:
        return "Pending"
    return "Up to date"


def eye_icons():
    icons = {}
    for state, color in (("all", "#d3e3e9"), ("some", "#edbd83"), ("none", "#848c96")):
        pixmap = G.QPixmap(18, 18)
        pixmap.fill(C.Qt.transparent)
        painter = G.QPainter(pixmap)
        painter.setPen(G.QColor(color))
        painter.drawPolygon([C.QPoint(x, y) for x, y in
                             ((2,9), (6,5), (11,5), (15,9), (11,13), (6,13))])
        painter.fillRect(7, 7, 4 if state == "all" else 2, 4, G.QColor(color))
        if state == "none":
            painter.drawLine(3, 15, 14, 3)
        painter.end()
        icons[state] = G.QIcon(pixmap)
    return icons
