# Aurora Theme user guide

**Version 2.8.0** · [Installation](README.md#installation) · [Updating](README.md#updating) · [Removal](README.md#removal)

Aurora installs three themes together. Choose **Aurora Pixel Dark** for the shortcuts and previews in this guide, **Aurora Modern** for grouped toolbars, or **Aurora Theme** for light panels and a graphite viewport. Keep all three folders together.

[First model](#first-model) · [Smart Tree](#smart-tree) · [Pie Menu](#pie-menu) · [Smart Pie Menu](#smart-pie-menu) · [Command Palette](#command-palette) · [Contextual Toolbar](#contextual-toolbar) · [Compact panels](#compact-panels) · [Appearance](#appearance) · [Aurora Start](#aurora-start) · [Modern](#aurora-modern) · [Troubleshooting](#troubleshooting)

## Pixel Dark shortcuts

| What you want to do | Default | Alternative |
| --- | --- | --- |
| Switch workbenches | Hold **Tab**, point, release | **F6**, **F7** or **F8** |
| Run a tool in the current workbench | Press **Ctrl+Space**, then click | **Shift+Space**, **Shift+Tab**, **Ctrl+Alt+Space** or **Disabled** |
| Find a command by name | **Ctrl+Alt+P** | **Shift+P**, **Ctrl+Shift+K**, **Ctrl+K** or **Menu only** |
| Show tools for selected geometry | **Shift+Q** | **Shift + right-click** in 3D, **Ctrl+Alt+Q** or automatic activation |
| Dismiss the open Aurora control | **Esc** | Release in the center of the Pie Menu to cancel |

Change these defaults under **Aurora → Aurora Settings…**. The shortcuts are specific to Pixel Dark. Plain **Q** remains available for Sketcher sequences such as **Q, S** and **Q, P**.

## First model

Try the three shortcuts in a new document. This exercise creates a cube. You can inspect the suggested tools without changing its edges.

1. Select **Aurora Pixel Dark** in **Edit → Preferences → General → Theme**, apply it and restart FreeCAD.
2. Create a new document. Click an empty part of the 3D view. Hold **Tab**, point to **Part** and release. If Part is absent, use the workbench selector or [edit your favorites](#pie-menu).
3. Press **Ctrl+Alt+P**, type `Part_Box` and select **Cube** in **Part**. Press **Enter** to create the solid. Use **Fit all** if the cube is outside the view.
4. Click one edge of the cube. Press **Shift+Q**. The toolbar should offer **Fillet** and **Chamfer**.
5. Hover over **Fillet** to preview the operation. Press **Esc** to close the toolbar, or click **Fillet** to start FreeCAD’s tool.

![Contextual Toolbar for a solid edge with Fillet, Chamfer, Normals and Measure](docs/images/edge.png)

The screenshots show FreeCAD 26.3 on Windows with Surface Offset installed. Your available tools, language and layout may differ. Surface Offset and Curves are optional.

## Smart Tree

Choose **Aurora → Smart Tree** or click the **Smart Tree** tab next to **Model**. Use the same menu to reopen it after closing. If Model is floating, hidden or in an overlay, the panel may open separately. You can drag its title bar to dock it.

![Smart Tree showing virtual folders and a favorite in a sample document](docs/images/smart-tree.png)

The panel lists objects in the active document. Folders are virtual. Opening the tree, searching and starring objects leave the document hierarchy, dependencies and geometry unchanged. Use **Model** to inspect the original dependency tree.

| Grouping | How objects are sorted |
| --- | --- |
| By Type | Sketches, curves, surfaces, shells, solids, offsets, Boolean operations, features, containers and other types. |
| By Workbench | Estimated from type, proxy and recognized names. Generic features can appear under Other. |
| By Visibility | The object's own visibility flag. A hidden parent can still mask a visible child. |
| By Status | Errors, pending updates and remaining objects based on FreeCAD state. This does not run a geometry check. |

- Type a label, internal name or type in the search box. Matching folders expand. Use **+** and **−** to expand or collapse all folders.
- Click a row to select the object. Use Ctrl for multiple objects. A selection in the 3D view highlights its object in the tree. Open its folder to see the highlight.
- Click **☆** to keep an object in Favorites. The same object remains in its category and counts once in the footer. Stars are stored in local Aurora preferences by document UID and internal object name. If an object name is reused, the star can follow that name.
- Click an eye to change visibility. A folder eye affects only its listed objects, including when filtered. An amber eye means mixed visibility. Click once to show all listed objects and again to hide them. Visibility edits use a FreeCAD transaction. Use **Undo** when enabled.
- Red text and **!** indicate errors. Hover over an object for its type and status. Finish active edits and tasks before selecting objects or changing visibility from this panel.

## Pie Menu

Use the wheel when you know which workbench you want. Open a document, focus its 3D view and keep the pointer over the model area. Hold **Tab** and move toward an icon. The center names the highlighted workbench. Release to switch.

![Pie Menu with Part highlighted and a mint square marking Part Design as active](docs/images/pie-menu.png)

The mint square marks the current workbench. Release without moving, return to the center or press **Esc** to cancel. Near a window edge the wheel shifts inward to stay visible.

### Set your workbench favorites

Open **Aurora → Aurora Settings… → Pie Menu**.

| Setting | How it works |
| --- | --- |
| Enable workbench pie menu | Enabled by default. Clear it to release the shortcut. |
| Workbenches | Choose the key to hold for switching workbenches. |
| Smart Pie Menu | Set the separate shortcut for tools or disable it. |
| Radius | 110–210 px. The default is 140 px. |
| Icon size | 24, 32 or 40 px. The default is 32 px, independent of the main toolbar. |
| Animate opening | Turns the opening animation on or off. |
| Hide workbench tabs | Collapses the dedicated horizontal workbench strip while the wheel is enabled. Clear this option to restore it. |
| Favorites | Choose one to eight different installed workbenches. Position 1 is at the top. The rest follow clockwise, skipping empty slots. |

![Pie Menu settings with eight numbered favorite positions](docs/images/pie-settings.png)

Choose **Apply** to save. **Cancel** discards pending changes. The wheel stays out of text fields, active task dialogs, document edit mode and active Draft commands.

## Smart Pie Menu

Click inside the 3D view. Press **Ctrl+Space** once, release the keys and move onto a segment. Read the tool name in the center and click to run it. Click the center or outside the wheel, or press **Esc**, to cancel. Dimmed commands are unavailable. A command may still require more input.

**Try it in Part.** Select the base solid first and the cutting solid second. Press **Ctrl+Space** and click **Cut** at the upper right. This runs the native Cut command in selection order. Changing the selection before clicking cancels the action.

| Part · Two solids | Sketcher · Editing | Surface Offset |
| --- | --- | --- |
| ![Cut highlighted](docs/images/smart-cut.png) | ![Line highlighted](docs/images/smart-sketch.png) | ![Stitch highlighted](docs/images/smart-offset.png) |

The top segment is the first suggestion. The wheel uses the active workbench and never switches it for you.

| Workbench | Examples |
| --- | --- |
| Part Design | Sketch, Pad and Pocket on a planar face. Fillet and Chamfer for solid edges. |
| Part | Primitives, Extrude, edge tools and Boolean operations. |
| Sketcher | New Sketch outside editing. While editing a sketch, draw lines, circles, arcs and rectangles, trim or constrain geometry. |
| Draft | Line, Wire and Rectangle. Move, Rotate and Offset come first with a selection. |
| Surface | Filling, Sections and Blend Curve. Extend Face comes first for a face. |
| Surface Offset | Six tools when the extension is installed and active. |

Under **Aurora → Aurora Settings… → Pie Menu**, both wheels share radius, icon size and animation. The smart shortcut works independently of the workbench wheel. Existing installations keep saved shortcuts. Choose **Ctrl+Space**, **Shift+Space**, **Shift+Tab** or **Ctrl+Alt+Space** here. All four open the same click-to-run menu. Other workbenches, editors and active tasks keep their normal key handling, except for the sketch tools during sketch editing.

## Command Palette

Use **Ctrl+Alt+P** or **Aurora → Command Palette…** when you know what you want to do but cannot find the button.

![Search results for offset with Native Offset selected and the Surface Offset preview visible](docs/images/command-palette.png)

1. Search by displayed name, workbench, description or command ID. Try `offset`, `Part_Box` or `Part Design Pad`.
2. Use **↑** and **↓** to browse. Check the workbench column when tools have similar names. The right panel shows the command ID and a preview if available.
3. Press **Enter**, double-click a result or click **Run**. Press **Esc** to leave without running anything.

**Switch + Run** activates the indicated workbench and checks the command again. If the command is unavailable, the newly activated workbench stays active. Finish open tasks and leave edit mode before switching.

- **All** searches registered commands and known tools for installed workbenches. Some extensions register tools only after first activation. Search for individual tools inside grouped buttons.
- **Favorites** lists commands saved with **Add favorite**. Select a saved command and choose **Remove favorite** to unpin it. These favorites are separate from the workbenches in the Pie Menu.
- **Recent** tracks the last 15 distinct commands launched through Aurora. Contextual Toolbar actions share this history. Favorites and history persist in your FreeCAD profile.

Choose **Shift+P** or another shortcut in **Aurora Settings… → Appearance → Command Palette**. Choose **Menu only** if you prefer the menu or if your desktop uses the available shortcuts.

## Contextual Toolbar

Use this toolbar when you already have geometry selected. Select in the 3D view or the Model tree, then press **Shift+Q** or choose **Aurora → Contextual Toolbar**. Hover for help, click a button to launch its tool, or press **Esc** to dismiss. Changing the selection closes the previous toolbar.

**A planar face in Part Design** can offer sketch creation, profile operations and offset tools.

![Planar face toolbar with Sketch, Pad, Pocket, Extrude, Offset, Normals, Extend, Thickness and Measure](docs/images/planar-face.png)

**A curved face on a solid** offers a shorter list.

![Curved face toolbar with Offset, Thickness and Measure](docs/images/curved-face.png)

| Selection | Tools you may see |
| --- | --- |
| One or more edges on a solid | Fillet, Chamfer, Normals, Measure |
| Two edges | Ruled Surface, Measure |
| Multiple faces | Stitch, Offset, Thickness, Measure |
| One solid | 3D Offset, Native Offset, Normals, Measure |
| Closed shell | Offset, Normals, Make Solid, Measure |
| Sketch outside edit mode | Pad, Pocket, Revolve, Extrude |
| Wire | Extrude, Make Face, 2D Offset, Measure |
| Two solids | Union, Cut, Intersection, XOR, Measure |

Suggestions depend on the selected geometry, active workbench and installed extensions. Clicking a tool can switch workbenches. FreeCAD checks whether the command can run. The toolbar cannot predict whether a particular geometric operation will succeed.

### Cut two solids in the right order

![Two-solid toolbar with Union, Cut, Intersection, XOR and Measure](docs/images/two-solids.png)

1. Select the whole solid you want to keep in the Model tree.
2. Hold **Ctrl** and select the solid you want to subtract. Both solids must overlap to remove material.
3. Press **Shift+Q** and click **Cut**. Aurora checks the selection order again after any workbench switch.

For an open-bottom enclosure, the cutter must reach the bottom face. A smaller solid completely inside the outer solid leaves an enclosed cavity. Check that the cutter reaches the intended opening before cutting.

### Choose when the toolbar appears

Open **Aurora → Aurora Settings… → Contextual Toolbar**.

| Mode | Behavior |
| --- | --- |
| **Manual** | The default. Use the keyboard shortcut, Shift + right-click or the Aurora menu. |
| **Automatic** | The toolbar appears near the bottom of the 3D view after a pause. It moves to the top for selections near the bottom. Manual shortcuts still work. |
| **Disabled** | Stop opening the toolbar and hide its Aurora menu entry. |

With **Shift + Right Click** enabled, select geometry first, then hold **Shift** and right-click in the 3D view. A plain right-click keeps the native context menu.

![Contextual Toolbar settings with Automatic activation and Shift+Q](docs/images/context-settings.png)

### Surface Offset integration

With the separate Surface Offset workbench installed, Aurora can suggest **Stitch**, **Offset**, **Normals**, **Extend** and **Make Solid** for compatible selections. A planar face on a solid can expose **Extend**. Selecting the entire solid gives a different set of tools. For commands outside that set, search the Command Palette.

Aurora uses the extension's local GIFs when available. The Surface Offset toolbar keeps its own hover help. Without the extension, the contextual bar can offer FreeCAD’s **3D Offset** and **Convert to Solid** where applicable.

## Compact panels

Pixel Dark marks the active dock tab with your accent color. Switch between **Model**, **Selection View** and **Smart Tree** using the native tabs. In Model, right-click an object and choose **Rename**. The editor uses the remaining row width and gives the text more vertical space. Press Enter to confirm or Esc to cancel.

Open **Transform** on an object. Expand **Snapping** to set increments or **Utilities** for additional actions. The colored U, V and W labels identify the axes. Use **OK** or **Cancel** at the bottom to finish.

With the FreeCAD Tasks overlay enabled, drag the three dots in the header within the overlay area. **Pin** locks the position for this task. Docked panels stay in place. Other tasks and unrecognized Transform layouts keep their native controls.

| Model and Rename | Transform |
| --- | --- |
| ![Model with an active rename field](docs/images/rename.png) | ![Compact Transform inspector](docs/images/transform.png) |

## Appearance

Open **Aurora → Aurora Settings… → Appearance**. Preview your choices, then click **Apply** or **Cancel**. Direct choices in the Aurora menu take effect immediately.

| Setting | Default | Other choices |
| --- | --- | --- |
| Accent | Mint | Ocean, Lavender, Copper, Coral or Sakura |
| Density | Normal | Compact or Comfortable |
| Toolbar borders | Pixel | Soft or Flat |
| Icon size | 20 px | 16, 24 or 32 px |
| Typography | Inter | Pixelify Sans or Jersey 10 for menus and tabs |
| Icon palette | Steel | Original colors of the Pixel artwork |
| Animated tooltips | On | Turn off to use static icons in the palette and text help on controls |
| Command Palette | Ctrl+Alt+P | Shift+P, Ctrl+Shift+K, Ctrl+K or Menu only |

![Appearance with Mint, Normal spacing and Pixel buttons](docs/images/appearance.png)

Select a color swatch to preview the accent in the dialog. The Part Design sample shows the selected toolbar style. Switch pages in the sidebar without losing pending edits. **Cancel** discards them across all pages.

- **Accent** highlights active workbench tabs, menu and tree selections, focus indicators and the Pie Menu. Icon artwork, lessons and 3D selection colors keep their own palettes.
- **Density** adjusts menus, tabs, toolbar margins and separators. Compact preserves the four-pixel frame of Pixel keys. Try **Compact** with **Soft** or **Flat** to fit more commands in a row.
- **Toolbar borders** changes the command buttons. Pixel keeps stepped key edges, Soft adds rounded outlines and Flat removes idle outlines. Extensions with custom controls may keep their own styling.

**Icon size changes FreeCAD’s global toolbar preference.** Reapplying Pixel Dark imports the viewport, navigation cube and Report view colors and sets the toolbar size to 20 px. Choose your preferred size again afterward. Technical fields use separate styling for legibility.

**Restore defaults** resets appearance, the Pie Menu, the palette shortcut and contextual toolbar settings. It keeps your saved command favorites and recent history. The dialog stages defaults until you click **Apply**. The Aurora menu resets them immediately.

### Animated help

Pause over a supported toolbar button to see an illustration and guidance. Moving away dismisses it. With a split button, the illustration follows the selected tool when FreeCAD supplies its ID. The catalog maps 682 command IDs to 152 reusable examples. Related tools share illustrations. Some commands show a pointer animation or standard help. Hovering does not run the command or change your document.

## Aurora Start

Choose **Aurora → Aurora Start** to return to the illustrated Start page. Use **New document** or **Open file**, click a recent file to load it, or open **Aurora Settings**. **FreeCAD Start** takes you back to the native page.

![Aurora Start with the pixel-art workshop, file controls and three sample documents](docs/images/aurora-start.png)

The page shows up to three recent FCStd files. It reads embedded thumbnails without opening the models. A placeholder appears when a preview is missing or cannot be read.

## Aurora Modern

Choose **Aurora Modern** in General preferences and restart FreeCAD. Use the **Aurora** menu to set toolbar density. Click a group to reveal its commands. Common tools can also appear beside the group.

| Density | Behavior |
| --- | --- |
| Auto | Adapts to available width. Draft and Sketcher use 20 px icons. Part, Part Design and Curves normally use 24 px. Surface Offset can show 32 px icons with inline labels on wide windows. |
| Compact | 20 px icons with group labels hidden |
| Standard | 24 px icons |
| Comfort | 32 px icons with labels below group icons and Surface Offset commands |
| Native | Restores the original toolbar arrangement while keeping Modern colors |

Window scaling, translations and custom layouts can cause overflow. FreeCAD retains control of the Draft tray, global and floating toolbars, and dock placement. The density choice is stored under `Preferences/AuroraModern/Density`.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Aurora is missing | Follow the [folder layout check](README.md#installation). Verify that `Mod/Aurora-Theme/InitGui.py` and `package.xml` are in the same folder. Restart FreeCAD. |
| The menu has density options but no Pie Menu | Switch from **Aurora Modern** to **Aurora Pixel Dark** and restart. |
| Tab moves focus | Click the idle 3D view and keep the pointer over it. Finish active tasks, close dialogs and leave sketch edit mode. |
| Shift+Q does nothing | Check the activation mode and shortcut. Select geometry in the active document and focus the 3D view or Model tree. Finish active operations first. |
| A shortcut is already assigned | Use the Aurora menu to choose another shortcut. Check desktop and workbench shortcuts as well. |
| A tool is missing or disabled | Check the selection, active document and installed workbenches. Activate an extension once to let it register its commands. |
| The toolbar tabs disappeared | Clear **Hide workbench tabs** in **Aurora Settings… → Pie Menu** and apply. |
| My installed copy looks older | Check the version in `package.xml` and follow [Updating](README.md#updating). A download contains only changes published to its branch. |

## Version history

| Pixel Dark | Introduced |
| --- | --- |
| 2.0 | Aurora Start, settings and illustrated command help |
| 2.1 | Clearer disabled icons, softer outlines, compact scrollbars, property headers, numeric editors and alert colors |
| 2.2 | Workbench Pie Menu |
| 2.3 | Command Palette, favorites and history |
| 2.4 | Contextual Toolbar and selection-based suggestions |
| 2.5 | Settings sidebar, six accents, interface density and toolbar borders |
| 2.6 | Smart Pie Menu for six workbenches |
| 2.7 | Smart Tree with virtual groups, search, favorites and visibility controls |
| 2.8 | Compact dock tabs, Model rename and Transform controls |

The screenshots and interaction checks used an isolated Windows FreeCAD 26.3 profile. Physical shortcuts, high-DPI layouts, third-party tools and Fedora Flatpak behavior may vary. See the [project overview and credits](README.md#package-contents) for artwork and font sources.
