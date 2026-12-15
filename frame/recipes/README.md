# Frame recipes (format 1)

A recipe is one JSON file that tells the frame plugin (`frame/src`) everything it draws. New look = new recipe;
new code only when a recipe cannot express it. `skeuopear.json` is GENERATED from `design/tokens.json` by
`generators/frame_recipe.py` (never edit it); the others are hand-written experiments that `extends` it.

Choosing: `$SKEUOPEAR_FRAME_RECIPE` (name or path), else `~/.config/skeuopear/frame.json` `{"recipe": "<name>"}`,
else `skeuopear`. Search path: `$SKEUOPEAR_FRAME_RECIPES_DIR`, then `<XDG_DATA_DIRS>/skeuopear/frame/recipes/`
(the image installs to `/usr/share/skeuopear/frame/recipes/`; a private skin adds its own directory first).
Reloaded when the file changes (new windows pick it up).

| key | meaning |
|---|---|
| `extends` | parent recipe name; deep merge, the child wins |
| `metrics.titlebar` · `border.{left,right,bottom}` · `resize_only` · `hairline` | px at 1x; resize_only = invisible grab margin; hairline = KWin-drawn outline just outside the window |
| `metrics.bezel` · `metrics.maximized` | bezel = px added on all four sides between frame and client (crt); maximized `"keep"` = borders stay when maximised (corners go square), default = flush (no side/bottom borders) |
| `corners.{all,top_left,top_right,bottom_right,bottom_left}` | `{"shape": "round"\|"square"\|"chamfer", "r": px}` or a number; KWin clips the window content to the same radii (chamfer clips round) |
| `corners.user` | `false` = the user's corner radii (skeuopearrc `[Frame]`) do not apply to this recipe |
| `bar.{active,inactive}` | `fill` (a paint), `highlight` (1 px top line), `line` (1 px bottom line, null = none), `alpha` (bar opacity, < 1 = translucent) |
| `hairline.{active,inactive}` · `body.{active,inactive}` | outline colour · colour of side/bottom borders |
| `title` | `family` (empty = system title font; Skeuopear = Ubuntu, pack D2), `px`, `weight`, `align` (center\|left), `color.{active,inactive}`, `shadow {dy, color, alpha}` |
| `buttons` | `style` bead\|flat, `diameter`, `gap`, `inset`, `layout` recipe\|system, `left`/`right` lists (close, minimize, maximize), `hover` group\|single (group = all glyphs show together), `maximize_glyph` plus\|arrows, `beads.<kind>` = [highlight, base, dark], `glyph.<kind>` |
| `shadow.{active,inactive}` | list of layers `{blur (sigma), alpha (0–255 or 0–1), dx, dy, spread, color}`; one shared 9-slice image per state |
| `translucency.blur` | ask KWin to blur behind the title bar |
| `ornaments` | list; `corner_guard` (book-corner caps on top corners, outside rim on bottom corners: `corners`, `size`, `overhang`, `radius`, `rivet`, `metal` [hi, base, dark]), `ribbon` (hangs from under the window: `at`, `inset`, `width`, `length`, `notch`, `color`), `stitch` (dashed seam inside the bar: `inset`, `color`, `width`) |

| `crt` | the window drawn as a monitor case (`konsole-crt`): `case` / `bezel` gradients (`["#a", …]` or `[[pos, "#a"], …]`, top → bottom), `edge`, `edge_width`, `shine` (rim line), `bezel_edge`, `screen_edge`, `bezel_radius`, `vents {count, x, width, height, pitch, color, shine}` (left of the chin), `led {x, r, colors [hi, base, lo], off}` (right of the chin), `inactive {desaturate, darken}` (inactive case greyer, LED off). Replaces bar/body painting; title + buttons as usual |

**Per-app recipes:** `per-app.json` (in the recipe dirs; not a recipe) maps words of KWin's window class (resource
name / class, lower case) to a recipe: `{"apps": {"org.kde.konsole": "konsole-crt"}}`. `~/.config/skeuopear/frame.json`
`"apps"` adds to / overrides it (`""` = that app keeps the main recipe); `$SKEUOPEAR_FRAME_APPS=off` turns it off.
The frame logs `window class "…" -> recipe "…"` when a map entry matches.

A **paint** is `"#rrggbb[aa]"` or `{"gradient": [c0, c1, …], "positions": […], "direction": "vertical"|"horizontal",
"material": {"kind": "linen"|"brushed"|"leather", "seed", "contrast", "cell", "pitch", "opacity"}, "grain": {"tile",
"white_max", "black_max", "seed", "opacity"}, "image": "file.png"}` — layers drawn in that order. Materials and grain
are drawn in code (no art); `image` is for private skins only (relative to the recipe file; never in this repo).

Ornament limits (KWin shadow = 9-slice): shadow-layer ornaments must sit within `size`/`inset` of a corner (the plugin
makes the corner tiles that big); along the edges the shadow is a stretched 1-px strip. The frame cannot paint over
the window's content, so bottom-corner pieces only show their outside part.
