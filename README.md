# Aurora Theme

Aurora includes three FreeCAD themes. The original light theme pairs a graphite viewport with compact panels and vector icons.

**Author:** Marcelo Marcon

## Aurora Pixel Dark

Choose **Aurora Pixel Dark** in General preferences and restart FreeCAD. Choose **Aurora Theme** to restore the light design. Keep the theme folders together. Pixel Dark pairs graphite panels with a 20 px pixel-art catalog for the built-in workbenches. Six original hand-drawn icons and the transparent placeholder are preserved. The other 1,567 assets use 1,148 distinct pixel designs built from command-specific symbols, shapes and modifiers. Related commands can share artwork across workbenches. The Original palette shows these designs in color. External workbenches can supply their own icons. Dock placement follows your existing layout.

### Aurora Start

Version 2.0 adds a pixel-art workshop to the native Start tab. Use **Aurora → Aurora Start** to return to it or **FreeCAD Start** to access the original page. The three most recent FCStd entries use embedded thumbnails when available. A placeholder appears when the preview is unavailable. Opening a card loads the file.

### Pixel Dark settings

Open **Aurora → Aurora Settings…** to preview the toolbar and choose **Apply** or **Cancel**. The direct menu shortcuts apply changes immediately. **Icon Size** offers 16, 20, 24 and 32 px and changes FreeCAD's global toolbar preference. Existing profiles keep their current size until you choose a size or reapply the pack. **Typography** switches menus and tabs between Inter, Pixelify Sans and Jersey 10. Technical values use separate styling. **Icon Palette** switches between Steel and the original colors of the Pixel SVGs. **Animated tooltips** shows short illustrations on FreeCAD toolbar buttons. The catalog maps 682 command IDs to 152 reusable examples, including commands from optional workbenches. Related operations share illustrations. Other standard FreeCAD buttons with an icon and help text can show an animated pointer and the command description. Split buttons follow the selected tool when FreeCAD includes its ID. Unavailable actions are labeled when Qt sends a tooltip event. Surface Offset keeps its own previews. The illustrations do not execute commands or modify your document. **Restore Defaults** sets 20 px, Inter, Steel and animated help. The last three choices are stored under Preferences/AuroraPixel. The menu for Modern is separate.

The active workbench tab has a mint underline. Tabbed Model and Tasks docks hide duplicate captions on supported FreeCAD overlay title bars while retaining the docking controls. The status bar uses a system monospace font.

The pack loads fonts into the application session only. Sources and licenses are included for [Pixelify Sans](https://github.com/google/fonts/tree/main/ofl/pixelifysans) ([OFL](Aurora%20Pixel%20Dark/fonts/pixelifysans-OFL.txt)) and [Jersey 10](https://github.com/google/fonts/tree/main/ofl/jersey10) ([OFL](Aurora%20Pixel%20Dark/fonts/jersey10-OFL.txt)).

### Pixel Dark toolbar finish

Pixel Dark uses stepped black keylines and a steel palette on its 20 px command buttons. Subtle teal and copper distinguish additive and subtractive tools. The active icon mode retains the source colors. Icons provided directly by FreeCAD or extensions can keep their own palette. Restart FreeCAD to reload the toolbar art. Reapply **Aurora Pixel Dark** to import the #202020 viewport and navigation cube colors. This also sets the global toolbar size to 20 px. Select another theme and restart to revert.

## Aurora Modern

Select **Aurora Modern** in General preferences and restart. The interface uses graphite panels, mint accents and a light blue-gray viewport. Keep the shared **Aurora Theme** folder installed. Open **Aurora** in the main menu to change the toolbar layout. The setting is saved under **Preferences/AuroraModern/Density**.

- **Auto** adapts to window width. Draft and Sketcher use 20 px icons, Part, Part Design and Curves normally use 24 px. Surface Offset uses 32 px with inline labels on wide windows.
- **Compact**, **Standard** and **Comfort** use 20, 24 and 32 px respectively. Compact hides group labels. Comfort puts labels below group icons and Surface Offset commands.
- **Native** restores the original toolbar arrangement while keeping the Modern colors.

Click a group to reach its commands, including nested primitive menus. Frequently used tools remain available beside the group. In narrow windows Auto reduces direct shortcuts. The Draft tray, global toolbars, floating bars and dock positions stay under FreeCAD control. Extra rows or overflow are possible with custom layouts, window scaling or longer translations. Surface Offset supplies its own animated help.

Tested with an isolated Windows FreeCAD 26.3 profile. Curves group definitions follow the external workbench and may vary by version. Interactive testing on Fedora remains pending.

## Installation

1. In the FreeCAD Python console, run `App.getUserAppDataDir()` to find your user data directory.
2. Place the project in its `Mod/Aurora-Theme` subdirectory. The package manifest should be at `Mod/Aurora-Theme/package.xml`.
3. Restart FreeCAD and select **Aurora Theme**, **Aurora Pixel Dark** or **Aurora Modern** under **Edit → Preferences → General → Theme**. Apply the change and restart FreeCAD to refresh the icons.

## Package contents

`package.xml` registers the theme. The `Aurora Theme` directory contains the Qt stylesheet, FreeCAD preferences, SVG icons, and the sidebar adjustments for the Model and Tasks panels. FreeCAD runs `post.FCMacro` when you apply the theme. At startup, `InitGui.py` loads the icons and panels when the theme is active.

See [icon sources and credits](Icon-Sources.txt) for the original artwork.

The package includes Inter for interface text. FreeCAD loads it automatically when Aurora Theme is active. See the [font license](Aurora%20Theme/fonts/OFL.txt).

## Removal

Select your previous theme and restart FreeCAD. To uninstall Aurora Theme, close FreeCAD and remove the `Mod/Aurora-Theme` directory. Earlier standalone experimental installers are managed separately.
