# Aurora Theme

Aurora Theme is a light theme for FreeCAD 1.1.4 with a graphite 3D background, icons for the built-in workbenches, and a compact sidebar.

**Author:** Marcelo Marcon

## Installation

1. In the FreeCAD Python console, run `App.getUserAppDataDir()` to find your user data directory.
2. Place the project in its `Mod/Aurora-Theme` subdirectory. The package manifest should be at `Mod/Aurora-Theme/package.xml`.
3. Restart FreeCAD and select **Aurora Theme** under **Edit → Preferences → General → Theme**. Apply the change and restart FreeCAD to refresh the icons.

## Package contents

`package.xml` registers the theme. The `Aurora Theme` directory contains the Qt stylesheet, FreeCAD preferences, SVG icons, and the sidebar adjustments for the Model and Tasks panels. FreeCAD runs `post.FCMacro` when you apply the theme. At startup, `InitGui.py` loads the icons and panels when the theme is active.

See [icon sources and credits](Icon-Sources.txt) for the original artwork.

The package includes Inter for interface text. FreeCAD loads it automatically when Aurora Theme is active. See the [font license](Aurora%20Theme/fonts/OFL.txt).

## Removal

Select your previous theme and restart FreeCAD. To uninstall Aurora Theme, close FreeCAD and remove the `Mod/Aurora-Theme` directory. Earlier standalone experimental installers are managed separately.
