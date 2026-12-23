# Aurora Theme integration map

Baseline inspected in Aurora Theme 1.2.5. Resolve paths from the repository root. Re-check names if the project has moved on.

| Existing location | What to preserve or adapt |
| --- | --- |
| package.xml | Native preferencepack with type Theme, stylesheet file and startup workbench. Keep author, license and original light pack. Verify how the target version registers additional packs before choosing a shared or separate package. |
| InitGui.py and Aurora Theme/post.FCMacro | Both use runpy to reach startup.py through the installed directory. Keep startup and applying a preference pack consistent. Avoid double initialization. |
| Aurora Theme/Aurora Theme.cfg | MainWindow/Theme, StyleSheet, View/BackgroundColor, Simple, Gradient, RadialGradient, General/ToolbarIconSize and Bitmaps/Theme/UseIconTheme. BackgroundColor is an unsigned packed value. Confirm encoding against the original #343D49 = 876431871 (0x343D49FF) before converting palette values. |
| Aurora Theme/Aurora-Theme.qss | Match existing selector specificity. Check QToolBar QToolButton, overflow control, QTabBar, QMainWindow separators, property editors, menus and disabled/checked/pressed combinations. Preserve functional hit targets. |
| Aurora Theme/startup.py | is_theme_active, resource paths, bundled Inter registration, Qt icon theme, icon cache, action lookup, tab and split-button refresh. |
| Aurora Theme/sidebar.py | The stylesheet guard explicitly tests Aurora-Theme.qss. Adapt the guard for Pixel. Preserve the compact layout state, retry handling and draggable divider. |
| Aurora Theme/icons/AuroraTheme/index.theme and scalable/ | Existing Qt theme ID AuroraTheme. Preserve command filenames, source metadata and case. Check Warning.svg versus warning.svg on Linux. |
| Aurora Theme/aurora-chevron.svg and submenu-arrow.svg | Cross-check QSS image URLs and QDir search prefix auroraui before substituting pixel artwork. |

## Variant isolation

Suggested identifiers for a separate Dark pack are display name and directory Aurora Pixel Dark, stylesheet Aurora-Pixel-Dark.qss, config Aurora Pixel Dark.cfg, icon theme AuroraPixelDark and Qt resource prefix aurorapixeldark. Substitute Beige consistently for the warm variant. Adapt these examples to the actual packaging approach. Do not globally rename the original pack.

The existing icon loader resolves an SVG resource stem, then the command ID. Prefer a small variant override map with fallback to existing art. If a separate installable package depends on the original catalog, explicitly handle that dependency or package the needed fallback resources. Keep theme-specific caches distinct. Inspect actual action IDs before adding aliases.

FreeCAD copies workbench icons into WbTabBar. Refresh both activation actions and displayed tabs, respecting text-only mode. Preserve child action resolution, the defaultAction of each split tool, submenu icon filling, Materials inspection fallbacks and Part toolbar groups. Reuse existing workbenchActivated scheduling. Guard against stale _aurora_schedule_icon_update, auroraMenuIconsConnected and _aurora_compact_sidebar state when switching variants. Prefer targeted updates over a global event filter.

## Verification boundaries

Aurora targets FreeCAD 1.1.4 on Fedora. A Windows FreeCAD 26.3 session is useful for local checks but is a separate environment. Exercise icon states on an open document. For Sketcher, enter edit mode. Test a long menu and a narrow side panel. Record mismatches by command ID, workbench and state.

The original native archive contains Aurora-Theme/package.xml one directory below the ZIP root. Match the actual installation folder expected by both entry points. Check generated archives for missing assets, double nesting, case differences and stray development files. Verify the original theme still activates independently.
