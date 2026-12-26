"""Build the command wheel from the active workbench and ordered selection."""
import FreeCAD as App
import FreeCADGui as Gui

TOOLS = {
    "PartDesign": "NewSketch Pad Pocket Hole Fillet Chamfer Mirrored Revolution",
    "Part": "Box Cylinder Extrude Revolve Fillet Chamfer Fuse Cut Common",
    "Sketcher": "CreateLine CreatePolyline CreateCircle CreateArc CreateRectangle Trimming ConstrainDistance ConstrainHorizontal",
    "Draft": "Line Wire Rectangle Move Rotate Offset Trimex Fillet",
    "Surface": "Filling GeomFillSurface Sections ExtendFace BlendCurve CurveOnMesh",
    "SurfaceOffset": "Stitch MakeSolid Offset Normals EndCaps ExtendToOpen Inspector",
}
LABELS = {"Sketcher_CreateCircle": "Circle", "Sketcher_CreateArc": "Arc",
          "Sketcher_ConstrainDistance": "Distance", "Sketcher_ConstrainHorizontal": "Horizontal",
          "Surface_GeomFillSurface": "Boundaries", "SurfaceOffset_EndCaps": "End Caps"}


def editing_sketch():
    doc = Gui.activeDocument()
    edit = doc.getInEdit() if doc else None
    return (edit and Gui.activeWorkbench().name() == "SketcherWorkbench"
            and edit.Object.isDerivedFrom("Sketcher::SketchObject"))


def stamp(context):
    edit = Gui.activeDocument().getInEdit()
    return (App.ActiveDocument.Name, Gui.activeWorkbench().name(),
            edit.Object.Name if edit else "", context["signature"]())


def candidates(bench, context, benches):
    prefix = bench.removesuffix("Workbench")
    if prefix not in TOOLS:
        return []
    base = [prefix + "_" + name for name in TOOLS[prefix].split()]
    if prefix == "Sketcher":
        if editing_sketch():
            return base
        return ["Sketcher_NewSketch", "Std_ViewFitAll", "Std_Measure"]
    title, suggested = context["suggestions"](bench, benches)
    first = [k for k in suggested.split() if k.startswith(prefix + "_")]
    if prefix == "PartDesign" and title.endswith(("Edge", "edges")):
        first = ["PartDesign_Fillet", "PartDesign_Chamfer"]
    elif prefix == "Draft" and title:
        first = ["Draft_Move", "Draft_Rotate", "Draft_Offset"]
    elif prefix == "Surface" and title in ("Planar face", "Curved face"):
        first = ["Surface_ExtendFace"]
    elif prefix == "SurfaceOffset" and title in ("Planar face", "Curved face"):
        first = ["SurfaceOffset_Offset", "SurfaceOffset_Normals", "SurfaceOffset_ExtendToOpen"]
    elif prefix == "Part" and not title:
        base.remove("Part_Revolve")
    return list(dict.fromkeys(first + base))[:8]


class Commands:
    def __init__(self, owner, context, palette):
        self.context = context
        self.owner = owner
        self.palette = palette

    def build(self):
        self.source = stamp(self.context)
        active = self.source[1]
        palette = self.owner.palette
        benches = palette.workbenches()
        keys = candidates(active, self.context, benches)
        palette.icons.clear()
        palette.benches = benches
        self.entries = self.palette["entries"](palette.lessons, benches, keys)
        items = []
        for key in keys:
            item = self.entries.get(key)
            if not item or not item.loaded or (item.bench and item.bench != active):
                continue
            caption = LABELS.get(key, self.context["CAPTIONS"].get(key, item.title))
            items.append((key, caption, palette.icon(item), Gui.isCommandActive(key)))
        return items

    def run(self, key):
        if self.source == stamp(self.context) and Gui.isCommandActive(key):
            self.owner.palette.dispatch(self.entries[key], lambda: self.source == stamp(self.context))
