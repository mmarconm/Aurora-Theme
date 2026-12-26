# Aurora Theme

Aurora includes three FreeCAD themes. The original light theme pairs a graphite viewport with compact panels and vector icons.

**Author:** Marcelo Marcon

[Illustrated user guide](DOCS.md) · [Installation](#installation) · [Keyboard shortcuts](DOCS.md#pixel-dark-shortcuts) · [Troubleshooting](DOCS.md#troubleshooting)

## Installation

The `homolog` branch includes **Aurora Pixel Dark**, **Aurora Modern** and the original **Aurora Theme**. Install the whole package once, then choose a theme in FreeCAD.

### 1. Find your FreeCAD Mod folder

In FreeCAD, open **View → Panels → Python console** and run the following line.

```python
import os; print(os.path.join(App.getUserAppDataDir(), "Mod"))
```

Use the path printed by your installation. These are examples for FreeCAD 26.3.

| Installation | User module folder |
| --- | --- |
| Fedora / Linux Flatpak | `~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod` |
| Linux native or AppImage | `~/.local/share/FreeCAD/v26-3/Mod` |
| Windows | `%APPDATA%\FreeCAD\v26-3\Mod` |

Close FreeCAD and create the `Mod` folder if needed. If you already have `Mod/Aurora-Theme`, see [Updating](#updating).

### 2. Install from ZIP or Git

**ZIP download**

1. [Download Aurora Theme from the homolog branch](https://github.com/mmarconm/Aurora-Theme/archive/refs/heads/homolog.zip).
2. Extract the ZIP and rename the folder containing `package.xml` from `Aurora-Theme-homolog` to **`Aurora-Theme`**.
3. Move that folder into the `Mod` folder from step 1.

**Git installation**

Open a terminal inside the `Mod` folder from step 1 and run this command on Linux or Windows.

```sh
git clone --branch homolog https://github.com/mmarconm/Aurora-Theme.git Aurora-Theme
```

For Fedora with FreeCAD 26.3 installed via Flatpak, you can instead run this complete example from any terminal.

```sh
mod="$HOME/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod"
mkdir -p "$mod" && git clone --branch homolog https://github.com/mmarconm/Aurora-Theme.git "$mod/Aurora-Theme"
```

**Check the folder layout**

FreeCAD loads Aurora from the exact path below. Keep the three theme directories together.

```text
Mod/
└── Aurora-Theme/
    ├── package.xml
    ├── InitGui.py
    ├── Aurora Theme/
    ├── Aurora Pixel Dark/
    └── Aurora Modern/
```

### 3. Activate the theme

1. Start FreeCAD and open **Edit → Preferences → General → Theme**.
2. Select **Aurora Pixel Dark**, **Aurora Modern** or **Aurora Theme**.
3. Apply the change and restart FreeCAD to load the icons and interface.

Pixel Dark includes hand-drawn icons for the optional Surface Offset workbench and its seven commands, including Smart Stitch and Surface Inspector. Both Steel and Original palettes are supported.

For Pixel Dark, open **Aurora → Aurora Settings…** to preview [accent colors, density and toolbar borders](DOCS.md#appearance), adjust icon size and typography, or configure animated tooltips.

If Aurora is missing, check that `package.xml` and `InitGui.py` are directly inside `Mod/Aurora-Theme/`. An extra directory from ZIP extraction or a different FreeCAD profile can prevent loading.

## Updating

Close FreeCAD first. For a Git installation on `homolog`, open a terminal in `Mod/Aurora-Theme` and run `git pull --ff-only`. For a ZIP installation, move the previous folder outside `Mod` as a backup and repeat the ZIP steps. Restart FreeCAD.

## Aurora Pixel Dark

Pixel Dark combines graphite panels, a mint selection color and a pixel-art icon catalog. The pack preserves six hand-drawn icons and a transparent placeholder. The other 1,567 assets use 1,148 distinct designs. Related commands can share artwork, and extensions can supply their own icons.

| Shortcut | Action | Guide |
| --- | --- | --- |
| Hold **Tab** | Point to a workbench and release to switch | [Pie Menu](DOCS.md#pie-menu) |
| **Ctrl+Space** | Click a tool in the current workbench. Existing users keep saved shortcuts | [Smart Pie Menu](DOCS.md#smart-pie-menu) |
| **Ctrl+Alt+P** or optional **Shift+P** | Search commands, save favorites and revisit recent tools | [Command Palette](DOCS.md#command-palette) |
| **Shift+Q** or **Shift + right-click** | Show tools for selected geometry | [Contextual Toolbar](DOCS.md#contextual-toolbar) |

Pixel Dark 2.8 adds [compact panels](DOCS.md#compact-panels), a wider Model rename field and a collapsible Transform inspector. The native Tasks dock keeps its current placement.

Open **Aurora → Smart Tree** for a [virtual folder view](DOCS.md#smart-tree) of the active document. Search, favorite and select objects without reorganizing the native Model hierarchy. Eye buttons change object visibility.

Start with [a cube and a fillet preview](DOCS.md#first-model). Explore [Aurora Start](DOCS.md#aurora-start), [appearance settings](DOCS.md#appearance) and [animated help](DOCS.md#animated-help). Reapplying Pixel Dark loads the viewport and navigation cube colors and sets FreeCAD's global toolbar size to 20 px.

The pack loads fonts for the application session only. See the sources and licenses for [Pixelify Sans](https://github.com/google/fonts/tree/main/ofl/pixelifysans) ([OFL](Aurora%20Pixel%20Dark/fonts/pixelifysans-OFL.txt)) and [Jersey 10](https://github.com/google/fonts/tree/main/ofl/jersey10) ([OFL](Aurora%20Pixel%20Dark/fonts/jersey10-OFL.txt)).

## Aurora Modern

Aurora Modern uses graphite controls, mint accents and a light blue-gray viewport. The **Aurora** menu controls grouped toolbars. Choose **Auto**, **Compact**, **Standard**, **Comfort** or **Native**. See [toolbar density and layout](DOCS.md#aurora-modern).

## Package contents

`package.xml` registers the theme. The `Aurora Theme` directory contains the Qt stylesheet, FreeCAD preferences, SVG icons, and the sidebar adjustments for the Model and Tasks panels. FreeCAD runs `post.FCMacro` when you apply the theme. At startup, `InitGui.py` loads the icons and panels when the theme is active.

See [icon sources and credits](Icon-Sources.txt) for the original artwork.

The package includes Inter for interface text. FreeCAD loads it automatically when Aurora Theme is active. See the [font license](Aurora%20Theme/fonts/OFL.txt).

## Removal

Select your previous theme and restart FreeCAD. To uninstall Aurora Theme, close FreeCAD and remove the `Mod/Aurora-Theme` directory. Earlier standalone experimental installers are managed separately.
