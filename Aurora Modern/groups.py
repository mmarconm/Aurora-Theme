"""Toolbar names and command IDs are independent of the UI language.
Each section starts at the given action. Favorites stay directly accessible.
"""
GROUPS = {
    "PartDesignWorkbench": {
        "Part Design Helper Features": [("", "Create", "PartDesign_Body PartDesign_CompSketches")],
        "Part Design Modeling Features": [
            ("", "Add", "PartDesign_Pad PartDesign_Revolution"),
            ("PartDesign_Pocket", "Remove", "PartDesign_Pocket PartDesign_Hole PartDesign_Boolean"),
        ],
        "Part Design Dress-Up Features": [("", "Modify", "PartDesign_Fillet PartDesign_Chamfer")],
        "Part Design Transformation Features": [("", "Pattern", "PartDesign_Mirrored")],
    },
    "PartWorkbench": {
        "Solids": [("", "Solids", "Part_Box Part_Cylinder")],
        "Part Tools": [
            ("", "Create", "Sketcher_NewSketch Part_Extrude"),
            ("Part_Mirror", "Modify", "Part_Fillet"),
            ("Part_MakeFace", "Surface", "Part_Loft Part_Thickness"),
        ],
        "Boolean Tools": [("", "Boolean", "Part_Cut Part_Fuse Part_Common Part_CheckGeometry")],
    },
    "DraftWorkbench": {
        "Draft Creation": [("", "Draw", "Draft_Line Draft_Wire Draft_Circle Draft_Rectangle")],
        "Draft Annotation": [("", "Annotate", "Draft_Dimension")],
        "Draft Modification": [("", "Modify", "Draft_Move Draft_Rotate Draft_Offset")],
        "Draft Utility": [("", "Layers", "Draft_LayerManager")],
        "Draft Snap": [("", "Snap", "Draft_Snap_Lock Draft_Snap_Endpoint Draft_ToggleGrid")],
    },
    "SketcherWorkbench": {
        "Sketcher": [("", "Sketch", "Sketcher_NewSketch Sketcher_EditSketch")],
        "Geometries": [("", "Draw", "Sketcher_CompLine Sketcher_CreateLine Sketcher_CreatePolyline Sketcher_CompCreateRectangles Sketcher_CompCreateConic Sketcher_CompCreateCircles Sketcher_ToggleConstruction")],
        "Constraints": [("", "Constrain", "Sketcher_CompDimensionTools Sketcher_Dimension Sketcher_ConstrainCoincidentUnified Sketcher_ConstrainCoincident Sketcher_CompHorVer Sketcher_ConstrainEqual Sketcher_ConstrainTangent")],
        "Sketcher Tools": [("", "Modify", "Sketcher_CompCreateFillets Sketcher_CompCurveEdition Sketcher_CompExternal")],
        "B-Spline Tools": [("", "Spline", "")],
        "Visual Helpers": [("", "Display", "")],
    },
    "CurvesWorkbench": {
        "Curves": [("", "Curves", "Curves_line mixed_curve join split")],
        "Surfaces": [("", "Surface", "SoS gordon Curves_BlendSurf2"),
                     ("Curves_SurfaceAnalysis", "Inspect", "Curves_SurfaceAnalysis")],
        "Misc.": [("", "Tools", "GeomInfo extract solid")],
    },
    "SurfaceOffsetWorkbench": {"Surface Offset": []},
}
