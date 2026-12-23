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
