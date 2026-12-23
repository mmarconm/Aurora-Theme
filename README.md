# Aurora Theme

Aurora includes three FreeCAD themes. The original light theme pairs a graphite viewport with compact panels and vector icons.

**Author:** Marcelo Marcon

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

For Pixel Dark, open **Aurora → Aurora Settings…** to adjust icon size, typography, colors and animated tooltips.

If Aurora is missing, check that `package.xml` and `InitGui.py` are directly inside `Mod/Aurora-Theme/`. An extra directory from ZIP extraction or a different FreeCAD profile can prevent loading.

## Updating

Close FreeCAD first. For a Git installation on `homolog`, open a terminal in `Mod/Aurora-Theme` and run `git pull --ff-only`. For a ZIP installation, move the previous folder outside `Mod` as a backup and repeat the ZIP steps. Restart FreeCAD.

## Aurora Pixel Dark

Choose **Aurora Pixel Dark** in General preferences and restart FreeCAD. Choose **Aurora Theme** to restore the light design. Keep the theme folders together. Pixel Dark pairs graphite panels with a 20 px pixel-art catalog for the built-in workbenches. Six original hand-drawn icons and the transparent placeholder are preserved. The other 1,567 assets use 1,148 distinct pixel designs built from command-specific symbols, shapes and modifiers. Related commands can share artwork across workbenches. The Original palette shows these designs in color. External workbenches can supply their own icons. Dock placement follows your existing layout.

### Pixel Dark 2.3 — Command Palette

Press **Ctrl+Alt+P** or choose **Aurora → Command Palette…**. Search by tool name, command ID, description or workbench. For example, try `offset`, `Part_Box` or `Part Design Pad`. Use **↑ / ↓** to inspect results and **Enter** or a double-click to run a tool. **Esc** closes the palette without running it.

- **Add favorite** pins a command to **Favorites**. **Recent** remembers the last 15 distinct commands launched from the palette. Both lists are stored in your FreeCAD profile.
- **Switch + Run** activates the indicated workbench and checks availability again before invoking the command. Switching is blocked during document edits, task dialogs and active Draft operations. If a tool is unavailable after switching, its workbench stays active.
- Results include registered tools and known command IDs from the preview catalog for installed workbenches. Some extensions appear only after their first activation. Group buttons may be omitted. Available previews use Aurora illustrations or the optional Surface Offset GIFs. Turn off **Animated tooltips** to show still icons.
- Change the shortcut under **Aurora → Aurora Settings… → Appearance → Command Palette**. Choose **Menu only** to disable the shortcut. If FreeCAD already uses the default shortcut, open the palette through the menu.

### Pixel Dark 2.2 — Workbench Pie Menu

Open a document, click the idle 3D view to focus it and hold **Tab** with the pointer over the model area. Move toward a workbench and release the key to switch. The mint square marks the active workbench. The center shows the highlighted name. Release in the center or press **Esc** to cancel. Near a window edge the wheel shifts inward to fit. Releasing without moving also cancels.

Open **Aurora → Aurora Settings… → Pie Menu** to configure the menu.

- Choose **Tab**, **F6**, **F7** or **F8**. Pick an unused key if a workbench or the desktop already handles your choice.
- Choose up to eight installed workbenches, clockwise from the top. Empty slots are skipped. The initial selection adapts to installed workbenches.
- Adjust the radius (110–210 px), icon size (24, 32 or 40 px) and opening animation.
- **Hide workbench tabs** collapses the dedicated horizontal tab strip while the menu is enabled. Clear this option to bring it back. The menu bar remains accessible.
- Choose **Apply** to save or **Cancel** to discard. Disable **Enable workbench pie menu** to return the key to FreeCAD.

The wheel stays out of dialogs, text fields, active task dialogs, document edit mode and active Draft commands. External tools may handle their own shortcuts. Surface Offset and Curves are optional.

### Pixel Dark 2.1

Version 2.1 adds clearer disabled icons in both palettes, softer key outlines, compact scrollbars and mint property headers. Numeric fields use a monospace font. Qt dialogs and context menus highlight the active choice. Standard error and warning dialogs use coral and amber headings.

Restart FreeCAD after updating. To load the lighter navigation cube and Report view colors, reapply **Aurora Pixel Dark** in **Edit → Preferences → General → Theme**. Applying the pack sets the global toolbar icon size to 20 px. Restore your preferred size in **Aurora → Aurora Settings…**.

### Aurora Start

Version 2.0 adds a pixel-art workshop to the native Start tab. Use **Aurora → Aurora Start** to return to it or **FreeCAD Start** to access the original page. The three most recent FCStd entries use embedded thumbnails when available. A placeholder appears when the preview is unavailable. Opening a card loads the file.

### Pixel Dark settings

Open **Aurora → Aurora Settings…** to preview the toolbar and choose **Apply** or **Cancel**. The direct menu shortcuts apply changes immediately. **Icon Size** offers 16, 20, 24 and 32 px and changes FreeCAD's global toolbar preference. Existing profiles keep their current size until you choose a size or reapply the pack. **Typography** switches menus and tabs between Inter, Pixelify Sans and Jersey 10. Technical values use separate styling. **Icon Palette** switches between Steel and the original colors of the Pixel SVGs. **Animated tooltips** shows short illustrations on FreeCAD toolbar buttons. The catalog maps 682 command IDs to 152 reusable examples, including commands from optional workbenches. Related operations share illustrations. Other standard FreeCAD buttons with an icon and help text can show an animated pointer and the command description. Split buttons follow the selected tool when FreeCAD includes its ID. Unavailable actions are labeled when Qt sends a tooltip event. Surface Offset keeps its own previews. The illustrations do not execute commands or modify your document. **Restore Defaults** sets 20 px, Inter, Steel and animated help. The last three choices are stored under Preferences/AuroraPixel. The menu for Modern is separate.

The active workbench tab has a mint underline. Tabbed Model and Tasks docks hide duplicate captions on supported FreeCAD overlay title bars while retaining the docking controls. The status bar uses a system monospace font.

The pack loads fonts into the application session only. Sources and licenses are included for [Pixelify Sans](https://github.com/google/fonts/tree/main/ofl/pixelifysans) ([OFL](Aurora%20Pixel%20Dark/fonts/pixelifysans-OFL.txt)) and [Jersey 10](https://github.com/google/fonts/tree/main/ofl/jersey10) ([OFL](Aurora%20Pixel%20Dark/fonts/jersey10-OFL.txt)).

### Pixel Dark toolbar finish

Pixel Dark uses stepped charcoal keylines and a steel palette on its 20 px command buttons. Subtle teal and copper distinguish additive and subtractive tools. The active icon mode retains the source colors. Icons provided directly by FreeCAD or extensions can keep their own palette. Restart FreeCAD to reload the toolbar art. Reapply **Aurora Pixel Dark** to import the #202020 viewport and navigation cube colors. This also sets the global toolbar size to 20 px. Select another theme and restart to revert.

## Aurora Modern

Select **Aurora Modern** in General preferences and restart. The interface uses graphite panels, mint accents and a light blue-gray viewport. Keep the shared **Aurora Theme** folder installed. Open **Aurora** in the main menu to change the toolbar layout. The setting is saved under **Preferences/AuroraModern/Density**.

- **Auto** adapts to window width. Draft and Sketcher use 20 px icons, Part, Part Design and Curves normally use 24 px. Surface Offset uses 32 px with inline labels on wide windows.
- **Compact**, **Standard** and **Comfort** use 20, 24 and 32 px respectively. Compact hides group labels. Comfort puts labels below group icons and Surface Offset commands.
- **Native** restores the original toolbar arrangement while keeping the Modern colors.

Click a group to reach its commands, including nested primitive menus. Frequently used tools remain available beside the group. In narrow windows Auto reduces direct shortcuts. The Draft tray, global toolbars, floating bars and dock positions stay under FreeCAD control. Extra rows or overflow are possible with custom layouts, window scaling or longer translations. Surface Offset supplies its own animated help.

Tested with an isolated Windows FreeCAD 26.3 profile. Curves group definitions follow the external workbench and may vary by version. Interactive testing on Fedora remains pending.

## Package contents

`package.xml` registers the theme. The `Aurora Theme` directory contains the Qt stylesheet, FreeCAD preferences, SVG icons, and the sidebar adjustments for the Model and Tasks panels. FreeCAD runs `post.FCMacro` when you apply the theme. At startup, `InitGui.py` loads the icons and panels when the theme is active.

See [icon sources and credits](Icon-Sources.txt) for the original artwork.

The package includes Inter for interface text. FreeCAD loads it automatically when Aurora Theme is active. See the [font license](Aurora%20Theme/fonts/OFL.txt).

## Removal

Select your previous theme and restart FreeCAD. To uninstall Aurora Theme, close FreeCAD and remove the `Mod/Aurora-Theme` directory. Earlier standalone experimental installers are managed separately.
