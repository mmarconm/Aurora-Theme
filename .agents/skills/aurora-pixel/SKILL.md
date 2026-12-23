---
name: aurora-pixel
description: Design, implement or review Aurora Pixel Dark and Beige variants for the Aurora Theme FreeCAD preference pack. Use for pixel-art command icons, retro Qt window and control styling, palette changes and visual regressions in these variants.
---

# Aurora Pixel

Work in the Aurora Theme repository. Read its AGENTS.md and inspect the current manifest before editing. Keep code, filenames, identifiers, documentation and user-facing theme strings in English. Reply in the user's language.

## Choose the target

- Use Dark for an unspecified first Aurora Pixel implementation. Follow an explicit choice of Beige or both. For changes to an existing variant, stay with that variant.
- Inspect the relevant visual reference with an image viewer before styling: [Dark](references/dark.png) or [Beige](references/beige.png). Use [the design guide](references/design.md) for colors, pixels and interaction states.
- Treat the screenshots as concept art. Match the visual language using the actual widgets, commands and layout. Preserve normal smooth 3D rendering, mouse behavior, shortcuts, docking, native window management and the user's workbench selection. The mouse model and Surface Offset panel are examples, not dependencies.

## Build on Aurora

Read [the implementation map](references/integration.md) before changing styles, icons, startup or packaging. Check the live checkout against the map. The original Aurora Theme must remain separately selectable with its appearance intact. Keep Pixel-specific rules, resource lookup and overrides scoped to the active variant. Prefer the smallest change to existing mappings.

For a full variant request, make the variant selectable and style the connected areas together: menu bar, workbench tabs, toolbars, Model and Tasks, property editor, inputs, dialogs, scrollbars and status bar. Redraw the requested icons on a pixel grid. Reuse the original catalog for unmapped commands and clearly report partial icon coverage. For a targeted request, update only the relevant areas.

Use the existing source and credits as the authority for icon identity, attribution and packaging. Keep Icon-Sources.txt, bundled font licenses and SVG metadata intact. Keep this skill, its screenshots and development artifacts out of the installable theme ZIP.

## Verify and hand off

- Check pack names, paths, XML, changed SVGs and icon lookups with exact case. Verify that switching back to Aurora restores its original style and does not duplicate callbacks or separators.
- Render changed icons at 20 and 24 px. Inspect a representative screen against the chosen reference at normal size. Check narrow fields, decimal points, minus signs, selection, keyboard focus, disabled buttons and split-button arrows.
- When a runtime is available, use an isolated preference profile for visual checks. Exercise Part Design, switch to Part, then return. Verify one split tool, a menu and Model/Tasks. Distinguish screenshots or component checks from a real FreeCAD session. Never claim Fedora validation from Windows.
- Report the variant, changed files, tested environment, unresolved visual differences and how to activate or revert the theme. Follow repository instructions for README.md and AGENTS.md updates. Leave the user's live preferences untouched unless asked to apply the theme.
