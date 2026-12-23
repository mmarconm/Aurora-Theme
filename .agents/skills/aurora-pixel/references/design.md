# Aurora Pixel visual language

The PNG references set the visual direction. These suggested sRGB values are starting points, not sampled specifications. Keep one semantic mapping for both variants.

| Role | Dark | Beige |
| --- | --- | --- |
| Work area and recessed fields | #19172A | #FFF5DF |
| Dock panels | #29243C | #F4E3C6 |
| Raised button | #49415F | #E7CBA3 |
| Section header | #594972 | #D7AD7F |
| Upper and left bevel | #9789B2 | #FFF9E9 |
| Lower and right bevel | #171323 | #986D48 |
| Outer keyline | #0D0C16 | #503222 |
| Text | #F5F1FA | #2D1D14 |
| Secondary text | #C5BDD7 | #685037 |
| Selection fill | #155653 | #075B54 |
| Selection text | #F3FFFA | #FFFFFF |
| Focus and active outline | #70F5CF | #006A60 |
| Viewport | #181927 | #302923 |

## Controls and windows

Keep the mockup's raised square buttons, stepped corners, crisp separators and inset fields. Use a one-pixel logical edge on each side and restrained highlights. Reverse the bevel for pressed buttons. Use a persistent fill or inset outline for checked tools. Give keyboard focus a distinct border. Muted disabled icons should keep a readable silhouette. Do not change padding between states.

Keep the current compact density, including the 4 px vertical menu/tab padding from Aurora 1.2.5 unless measured clipping requires a change. Avoid large radii, blurred shadows, neon glows, decorative textures and gradients on every widget. Style Qt client areas. Desktop title bars, 3D overlay, grid and navigation cube may have separate owners. Do not replace native window decorations to force a match.

Use mint or petrol green for the active tab and selection. Keep the viewport dark in both palettes. Let FreeCAD render material shading and geometry. No pixel filter on the 3D view.

## Icon construction

Design first at the actual 20 px toolbar size. A 20 × 20 SVG viewBox with integer filled rectangles or closed stair-step paths is a good baseline. Check the existing 24 px preview separately. One dark outer contour, one lit upper edge, two or three flat tones per material, transparent background. Avoid fractional half-pixels, thin diagonals and tiny lettering. Inspect native Qt rasterization at the target display scale. Fractional scaling can soften pixel edges.

Start with the six original Aurora designs when a first icon family is needed: Sketch, Pad, Pocket, Hole, Fillet and Chamfer. Preserve silhouettes and additive teal versus subtractive copper cues. Distinguish operations by shape as well as hue. Leave space for a menu arrow on split tools. Recoloring a smooth SVG alone does not produce pixel art.

## Typography

Favor bitmap-like lettering for titles and tabs when an appropriate licensed font is available. Keep bundled Inter for measurements and dense property tables by default. Test 0/O, 1/l, decimals, negative offsets, degree signs, accents and cubic units. Do not fetch or bundle new fonts without checking redistribution rights. Keep system fallbacks for missing glyphs.
