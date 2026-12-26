# Aurora Theme project memory

Aurora Theme is Marcelo Marcon’s FreeCAD UI theme. The target installation is FreeCAD 1.1.4 on Fedora. Keep the source, identifiers, comments, documentation and user-visible theme strings in English. Preserve upstream artwork attribution in Icon-Sources.txt and the SVG metadata.

## Design and entry points

- Light panels and inputs, graphite viewport (#343D49), compact Model/Tasks tabs, 20 px command icons, teal and copper modeling accents. Keep focus and disabled states distinguishable. The user prefers native UI adjustments when a simple drag or preference suffices.
- Install this repository as Mod/Aurora-Theme. The root package.xml registers the native preference pack. The display name and pack directory are both Aurora Theme. The Qt icon theme ID is AuroraTheme.
- InitGui.py and Aurora Theme/post.FCMacro both dispatch to Aurora Theme/startup.py. The latter establishes the Qt icon search path, applies command icons after workbench activation and starts sidebar.py. Keep these entry points consistent when renaming or packaging.
- Aurora Theme/Aurora-Theme.qss controls widgets. Aurora Theme/Aurora Theme.cfg sets the viewport and other preferences. The icon catalog is in Aurora Theme/icons/AuroraTheme/scalable. The native ZIP must have Aurora-Theme/package.xml exactly one directory below its root.

## Completed work

- Migrated the project to the Aurora name and English, and recorded Marcelo Marcon as author. Added explicit light input backgrounds and text colors, softened the borders of groups and Start page cards, and packaged the sidebar and icons with the stylesheet.
- Six operations have original designs: Sketch, Pad, Pocket, Hole, Fillet and Chamfer. Most other assets are palette adaptations of FreeCAD 1.1.4 SVGs. The Windows checkout contained 1,574 scalable SVGs at review time. Upstream has both Warning.svg and warning.svg; check filename case when building for Linux.
- Fedora screenshots from December 5, 2026 show the graphite viewport, compact panels and many themed toolbar icons across Part Design, Part, Sketcher, Draft, Points, Assembly and Spreadsheet. They also show legacy-colored workbench tabs and the additive/subtractive primitive buttons. Screenshots alone do not identify every command or its enabled state.
- Version 1.1.1 updates the workbench activation actions and the displayed WbTabBar icons, and handles child actions and the selected toolbar icon of split buttons. FreeCAD 1.1.4 source references: src/Gui/Action.cpp, src/Gui/WorkbenchSelector.cpp and src/Mod/PartDesign/Gui/CommandPrimitive.cpp.

- Version 1.2.0 increases color separation across the SVG catalog. Graphite outlines, blue faces, teal, amber and green details use a wider lightness range for the 24 px toolbar. Toolbar boundaries are visible in both orientations. Part gets additional separators inside Solids, Part Tools and Boolean Tools. Part Design already separates additive, subtractive and Boolean features.

## Aurora Pixel Dark

Version 1.3.0 registers a second theme in the same manifest. Pixel Dark uses a separate QSS, viewport and AuroraPixelDark icon theme with six overrides. The shared startup script switches catalogs and menu handlers. Pixel uses native dock titles and layout. Keep the light pack installed for fonts, scripts and fallback icons. Check both directions of theme switching on Fedora, especially split buttons, menu icons and the Model/Tasks divider.

Version 1.4.0 follows Marcelo’s Windows 26.3 screenshots and Aseprite reference. Use neutral graphite panels and viewport (#202124), muted metal bevels and mint focus. The Pixel catalog mirrors the light catalog with six custom drawings, 1,567 grid conversions and the transparent none.svg placeholder. Third-party commands are outside this catalog. Reapply the pack to import the new viewport color.

## Verification and next steps

Version 1.2.5 increases vertical padding from 2 px to 4 px on menu bar items and workbench tabs after Marcelo found both strips too tight on Fedora.

Version 1.2.4 sets the native General/ToolbarIconSize preference to 20 when the pack is applied. The menu strip uses graphite with light text. Menu items, workbench tabs and horizontal toolbars use less vertical padding. The desktop continues to manage window decorations. Compare the Draft and Spreadsheet layouts on Fedora after reapplying the pack.

Version 1.2.3 supplies a right-pointing submenu chevron through the auroraui Qt search path. In Part Design, additive operations use teal accents and subtractive operations use copper accents. The horizontal divider between the model tree and properties has a thin visible line, a five-pixel drag target in the compact sidebar and a stronger hover color. Marcelo will check these changes on Fedora.

Version 1.2.2 fills empty submenu headers from a visible child command when a menu opens. The Part Design screenshot showed icons inside Additive Primitive and empty category headers. The Materials_InspectAppearance and Materials_InspectMaterial commands have dedicated catalog fallbacks. Fedora verification is pending for these entries and for menus rebuilt after switching workbenches.

Version 1.2.1 bundles Inter for menus, workbench tabs, panels and dialog controls. Startup registers it with Qt for the FreeCAD session. Compact controls retain their 12 px size. Marcelo will review readability and tab widths on Fedora.

Marcelo is handling the Fedora tests for 1.2.0. Start with EngineBlock in Part at 24 px and compare icon recognition, group boundaries and the overflow menu to the previous screenshot. Check a second workbench and return to Part to confirm stable separators. The December 5 evening screenshot shows updated workbench tab icons. Enabled-state checks and a full inventory of remaining mismatches are still pending.


1. On Fedora, restart with the updated checkout. Compare the seven workbench tabs, including Sketcher, Draft and Assembly. In Part Design, choose a different additive and subtractive primitive and verify that the main button follows the most recent choice.
2. Exercise Sketcher in sketch edit mode, Points with a point cloud, Assembly with an active assembly, and Spreadsheet with an open sheet and selected cells. The original screenshots showed EngineBlock and several disabled commands. Record tooltip, command ID, enabled state and workbench for any remaining mismatches.
3. Check shared navigation controls, body/sketch task buttons, and Draft's auxiliary toolbar separately. Some widgets assign pixmaps directly or rebuild their buttons. Trace the actual resource and caller before adding duplicate SVGs.
4. For regressions, compare the same document and UI state on Fedora. Locally, verify XML/SVG parsing, render changed icons at 24 px, test the selector and split buttons with Qt, then verify the ZIP contains the current checkout and excludes .git. Local Qt component tests do not establish full FreeCAD behavior.

Update this file when a design decision changes, a Fedora result is reported, or a remaining mismatch is resolved. Keep installation instructions in README.md.

## Aurora Modern

Version 1.5.0 adds a third pack with graphite controls, a light blue-gray viewport (#d4dce6), the shared vector catalog and original group symbols. The Aurora menu only controls recognized horizontal modeling bars. Keep group definitions in Aurora Modern/groups.py and use command IDs, not translated captions. toolbar.py limits button sizes without hiding shared actions, reuses split-menu children and temporarily joins adjacent rows. Restore constraints and toolbar breaks when leaving Modern. Keep Surface Offset buttons intact for its own hover previews. Do not restructure the Draft tray or force dock placement.

Windows FreeCAD 26.3, Qt 6.11.3, isolated offscreen profile at 1536 px: observed single modeling rows for Part Design, Part, Draft, Sketcher edit mode and Surface Offset. Exercised density changes, Native restoration, switching to Pixel and Part_Box from Solids in a temporary document. Sketcher shortcuts were subsequently aligned with observed 26.3 command IDs. Verify interactive resizing, custom layouts, third-party Curves, high DPI and Fedora manually. Do not promise a fixed top height.

## Pixel Dark toolbar refinement

Use #2C2C30 panels, #333333 toolbar strips, #292B30 key faces and #202020 recessed fields and viewport. Five original sliced key SVGs provide stepped black outlines, raised and pressed edges, keyboard focus and disabled states. Keep the 4 px slices and zero inter-button spacing. steel.py remaps only the pixel catalog in memory and preserves the source art for Qt Active mode. Keep the SVG originals and attribution intact. Native and third-party icons outside the catalog can retain their original colors.

Windows FreeCAD 26.3 with Qt 6.11.3, isolated offscreen profile: inspected Part Design, Part and Part Design again, horizontal and vertical bars at 20 px, vertical at 24 px, split primitive menu count, disabled states, sample numeric fields and switching back to the light catalog. Confirm live hover, keyboard focus, Tasks, scaling and Fedora manually.

Pixel Dark dock controls use FreeCAD 26.3 OverlayTitle and the Overlay, Float and Close buttons. Suppress native icons only for those three. Windows offscreen Model preview confirmed 18 px controls, a borderless scrollbar and a 5 px splitter with a single visible line. Tasks and Fedora still need interactive review.

## Pixel settings

Pixel Dark owns the Aurora menu only while active. settings.py uses the global General/ToolbarIconSize preference and AuroraPixel/Typography and IconPalette. Preserve existing icon sizes on startup. Defaults are 20 px, Inter and Steel. Keep the Google Fonts OFL files with the two TTFs. Use display faces only for menus and tabs, a system monospace status font and Inter for technical values. The active workbench tab has a mint underline. Hide only duplicate OverlayTitle text on tabified Model and Tasks docks.

Tested with isolated Windows FreeCAD 26.3 and Qt 6.11.3. Verified all four toolbar sizes on Part Design, three fonts, palette change, tabbed Model controls, Part activation, restart persistence, reset and switching to Modern, light and Pixel without duplicate menus. Check interactive docking and high DPI on the user's setup and Fedora. External icons remain under the control of their workbenches.

Readability update after Windows feedback: Inter 13 px is the default for menus and tabs. Pixelify Sans remains optional at 17 px semibold. Preserve explicit choices. Verified in isolated FreeCAD 26.3 at 1920 logical pixels.

## Pixel symbol catalog

The 1,567 automatic grid conversions from 1.4.0 have been replaced with 1,148 distinct designs composed on a 20 by 20 grid. Preserve the six original hand-drawn assets, none.svg, resource filenames, upstream metadata and Icon-Sources.txt. Related commands can share a silhouette across modules. Additive and subtractive operations also use plus and minus marks. Avoid deriving future artwork by downsampling complex source icons.

Windows FreeCAD 26.3, Qt 6.11.3, isolated profile. All 1,574 SVGs parsed and produced non-null icons at 20 and 24 px. Visually sampled Part Design, Part, Draft and Sketcher. Manual recognition checks for other workbenches and Fedora are pending. External commands can supply independent artwork.

## Pixel Dark 2.0

Keep welcome.py inside the native StartView stack and preserve the original page. Only read bounded embedded thumbnails until a file is explicitly opened. settings.py owns the dialog and the lifecycle of the Start page and previews.py. Keep animation local to enabled supported toolbar buttons and leave extension tooltips alone. Preserve native tree actions, property editors and navigation cube geometry.

Windows FreeCAD 26.3 with Qt 6.11.3 in an isolated offscreen profile verified a recent document opening, switching Start pages, dialog apply and cancel, Pad tooltip activation and dismissal, and rendering all 18 lesson cards. Check navigation cube colors, display scaling and Fedora manually. Reapplying Pixel also sets the global toolbar icon size to 20 px.

### Expanded toolbar help

Use catalog.py for command IDs and scenes.py for additional procedural examples. Keep previews.py responsible for resolving FreeCAD's active child ID from toolbar help, the original scenes, timers and event cleanup. Avoid inferring tool semantics from localized captions. Keep SurfaceOffset_ commands and custom tooltip formats untouched. Buttons without a lesson may use the generic animated icon and FreeCAD's own text. Disabled buttons may receive help when Qt dispatches ToolTip.

An isolated Windows FreeCAD 26.3 inventory recorded 916 IDs. Of 682 mappings, 639 matched that inventory. All recorded IDs in Part, Sketcher, Draft, Surface, Assembly, Spreadsheet and TechDraw were mapped. PartDesign_Migrate and PartDesign_WizardShaftCallBack have no specific lesson. Checked the additional renderers at three animation positions and sampled toolbar events and split buttons. Catalog coverage does not verify every interactive command, external workbench or translation.

## Pixel Dark 2.1

Keep the four-pixel toolbar slices and charcoal perimeter. Both palettes share the luminance-based disabled ramp in steel.py. Only the Pixel catalog uses this renderer. Keep the FreeCAD controls for numeric input, navigation and property editing. The pack supplies lighter NaviCube colors and coral/amber OutputWindow colors on reapplication.

Windows FreeCAD 26.3, isolated offscreen profile. Checked both palettes, Part Box properties, a context menu, numeric editors and separate critical and warning dialogs. A reused QMessageBox can retain its first heading color if its icon changes after styling. Fedora Flatpak, actual cube rendering, Report view colors and high DPI still need interactive validation.

## Pixel Dark 2.2

pie_menu.py owns the hold-to-switch overlay, the Pie Menu settings page and the event filter. Use Std_Workbench activation actions for labels and icons, persist internal IDs under AuroraPixel, and keep Qt focus in the active 3D view. Never intercept Tab globally as a shortcut. Check task dialogs, document edits and App.activeDraftCommand before starting and committing a switch. Collapse only the dedicated horizontal Workbench strip and restore height constraints when leaving Pixel.

Isolated Windows FreeCAD 26.3 with simulated Qt keys and cursor positions verified Part Design → Part → Part Design, Tab and F6, repeat release, Escape and center cancellation, Sketcher edit exclusion, a modal dialog, seven favorites, restored defaults and tab height restoration on controller switch. Verify physical key handling, 3D overlay composition on native OpenGL, external commands and Fedora Flatpak manually.

## Pixel Dark 2.3

command_palette.py searches registered command metadata and known lesson IDs for available workbenches. Keep indexing free of workbench activation. Resolve native commands by ID again at dispatch and guard switches during edits or tasks. Keep the QDialog, shortcut and preview lifetime scoped to PixelSettings. Reuse the lesson renderer and optional Surface Offset GIFs without importing the extension. Ctrl+Shift+P belongs to Std_SendToPythonConsole on Windows 26.3.

Windows FreeCAD 26.3 isolated offscreen profile. Verified Ctrl+Alt+P, arrows, Escape, PartDesign to Part with Part_Box, disabled Part_Cut, Std_ViewFitAll with selection, Surface Offset preview, empty results, saved history and favorites, menu-only mode and shortcut cleanup on theme changes. Check desktop shortcuts and extension commands on Fedora manually.

## Pixel Dark 2.4

context_toolbar.py observes selection changes and uses the same command lookup, previews and guarded execution as the palette. Keep manual activation by default. Preserve Sketcher's Q sequences. Check the ordered document, object and subelement references before and after workbench activation. Stop the selection observer, timers and event filter on theme exit. Never modify geometry from hover or selection callbacks.

Isolated Windows FreeCAD 26.3 verified manual and automatic opening, Escape, disabled mode, edge, planar and cylindrical face, sketch and two-solid suggestions, an optional Surface Offset GIF, Cut operand order in both directions on temporary objects, edit mode exclusion and controller changes. Verify Fedora Flatpak, physical shortcuts, third-party commands and linked subobjects manually.
## Pixel Dark 2.5

Keep Accent, Density and Borders in AuroraPixel. appearance.py owns the optional main-window QSS layer. Remove only that layer on controller shutdown. Mint, Normal and Pixel preserve the original pack stylesheet. Stage edits in SettingsDialog and preview them locally until Apply. Keep density independent of the global toolbar icon size. Leave viewport colors and illustration palettes alone.

Windows FreeCAD 26.3, isolated offscreen profile. Verified Cancel, Apply, Ocean with Compact and Soft across a restart, Copper with Comfortable and Flat, restoring defaults and removing the style layer when switching controllers. Check Pie Menu interaction, high DPI, third-party toolbar layouts and Fedora manually.
## Pixel Dark 2.6

smart_pie.py builds command segments for the current workbench. Keep wheel drawing, input and cleanup in pie_menu.py. Share selection signatures with the contextual toolbar and reuse the palette for icon lookup and guarded dispatch. Avoid automatic workbench changes. Limit the edit exception to Sketcher tools inside an active sketch. The workbench shortcut remains separate.

Windows FreeCAD 26.3 isolated offscreen profile. Simulated keyboard and pointer events opened all six tool wheels, including Sketcher edit and Surface Offset. Checked edge and solid ordering, Escape, selection change cancellation, Box creation and Cut with Box as base and Cylinder as tool, alternative shortcut, settings exclusion and Tab. Verify physical shortcuts, high DPI and Fedora manually.
## Pixel Dark 2.7

smart_tree.py owns the dock, coalesced document updates and selection sync. tree_groups.py provides classification and pixel icons. Never reparent document objects. Treat source workbench as a heuristic and object visibility as a local flag. Only explicit eye actions or Space may edit visibility. Store favorites in AuroraPixel by document UID and internal name. Remove both observers and detach the dock on theme exit.

Windows FreeCAD 26.3, isolated offscreen profile. Verified group modes, rename, error indication, filtered visibility and Undo, selection order, document switching, favorites, reopening and zero/one Smart Tree dock on light/Pixel transitions. Verify large assemblies, nested visibility, custom dock arrangements, saved document identifiers and Fedora manually.

### Sketcher on-view dimensions

FreeCAD 26.3 on Windows can collapse the inner qt_spinbox_lineedit to 1 px and reset its text to black when an on-view quantity changes width. Keep DimensionEditors scoped to no-button Gui::QuantitySpinBox editors under Gui::View3DInventor and remove its event filter on theme exit. The isolated rectangle test confirmed legible focused and inactive values including -123.45 mm and 12345.67 mm. Check other display scales and Fedora manually.

### Pixel shortcut and placement refinement

Keep Tab hold-to-switch separate from the click-to-run Smart Pie Menu. Ctrl+Space belongs to the Python console only when that widget has focus. Preserve saved shortcuts. Shift+P is an optional palette shortcut. Shift + right-click requires a selection in the 3D view and can be disabled independently. Automatic placement uses the selection cursor position and the 3D view bounds.

Windows FreeCAD 26.3 isolated profile with simulated Qt input. Verified Shift+P launch and typing P in Smart Tree search, Ctrl+Space release without dispatch, Box by click, outside click, Escape, Shift + right-click and both automatic toolbar positions. Check physical mouse navigation, OS shortcuts and Fedora manually.

## Pixel Dark 2.8

- Keep panel styling local to Pixel Dark. Resize the native Model editor and adapt only recognized Transform layouts. Preserve the Tasks dock, native actions and original controls on teardown.
- Verified in an isolated FreeCAD 26.3 Windows profile offscreen. Checked Rename, Selection View, 344 px Transform overlay, drag, pin, foldouts, Cancel, reopen, OK, Sketcher isolation and theme switching. Manual Windows and Fedora checks remain pending.

## Pixel Dark · Surface Offset

- Eight original 20 px SVGs use the exact SurfaceOffsetWorkbench and SurfaceOffset_* identifiers. Keep the stock icons in the Surface Offset package independent. The Pixel palette uses these assets even before command registration.
- Checked SVG parsing and rendering with Qt 6.11.3 at 20 and 24 px in Steel and Original. Manual toolbar and menu verification pending.
