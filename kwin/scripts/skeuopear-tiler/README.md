# Skeuopear tiler (RUN 1 R1J, review-2 changes R2K)

Automatic tiling as a KWin declarative script on **KWin's own tiles** (`Workspace.rootTile(output, desktop)`, KWin 6.8):
KWin keeps drawing/resizing the tiles, its tile-border drag and the Meta+T editor still work. Functionality, not a tiled look.

| Behaviour | How |
|---|---|
| Automatic placement | `grid` (default, user packs D3 + R2-7t; old name `grid-spiral` still read): 1 full · 2 halves · 3 left + right stacked · 4 = 2×2, the 4th under the 1st · 5th and 6th halve the BOTTOM quarters side by side at their middle (bottom-left first, new window on the right half) · the 7th and later open floating, on top (`maxTiled`, 6). Glued by hand (drag/Meta+Shift+F) up to 8: the top quarters halve the same way. Also `dwindle` and `columns` (the user's 25/50/25 KWin layout, centre first, then right, left, then stacked sides). Pure maths in `contents/ui/layouts.js`. |
| Keys (global shortcuts, rebindable) | swap Meta+Alt+Shift+arrows · move the tile divider Meta+Ctrl+Alt+arrows (5 %) · float/glue Meta+Shift+F · next layout Meta+Shift+L · to the main slot Meta+Shift+Return · on/off for this desktop Meta+Shift+T · focus = KWin's own Meta+Alt+arrows |
| Per desktop on/off | OFF by default (R2-7t): Meta+Shift+T switches it on for this desktop. Each desktop × screen is its own space; off = windows float where they are, the desktop gets the 25/50/25 tiles back. On/off and the layout of each space are saved in `~/.config/skeuopear-tilerrc` (`[Spaces] spaces` = JSON keyed `<desktop id>|<output>`) and read back after a KWin restart |
| Drag off = floats | drag a glued window ≥ 40 px: it floats (KWin restores its own size), the rest close ranks; < 40 px = a slip, back in its slot |
| Drag back = glued | over the middle half of a slot a light glass slot (pack D3 "colar" b) shows where it lands; drop = glued there; drop elsewhere = floats |
| Not tiled | dialogs/transients, fixed-size, full-screen, skip-taskbar, all-desktops windows; minimised windows leave the layout and come back to their place |
| Switched off | `Component.onDestruction` gives every desktop the user's columns back |

Config keys (kwinrc `[Script-skeuopear-tiler]`): `layout` (`grid`), `enabledByDefault` (false), `maxTiled` (6), `userWidths` (`0.25,0.5,0.25`), `padding` (4),
`glass` (`window` | `outline` = KWin's own outline), `unminimiseDelay` (60 ms).

Traps found (nested KWin 6.8.4):
- `import QtQuick.Window` clashes with KWin's `Window` type → import it `as QW`.
- the glass window must be `show()`n (setting `visible` stays false inside KWin's QML engine).
- removing a tile hands its windows to a neighbour tile; a minimised window resized that way came back with stretched
  contents for good (Qt client) → minimised windows leave their tile before a rebuild, re-glue 60 ms after unminimise.
- KWin writes tile trees to kwinrc, so the automatic layouts land there; the off switch / script unload restores 25/50/25.
- scripts cannot write kwinrc → the saved state uses QtCore `Settings` with its own file (`location`), which KWin's QML engine allows.
- a window that comes back from minimise when 6 are already tiled is glued as the 7th (top-left quarter halves): the cap only stops NEW windows.

Tests: `tests/tiler/` (nested KWin, fake input, screenshots; `go.sh TAG tests/tiler/t1-place.sh` etc.).
