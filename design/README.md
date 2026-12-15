# design/ — Skeuopear's look as data

`tokens.json` is the ONE place where Skeuopear's colours, sizes, radii, gradients, shadows and the title-bar grain live
(Dark only). Everything that draws Skeuopear reads it; nothing copies its numbers.

| Reader | What it takes |
|---|---|
| SC1 sketches (`~/Claude/Memories/Sketches/skeuopear/_src/sc1.py`) | everything; a missing key is an error, never a default |
| Phase D: Kvantum + Aurorae (not written yet) | window, titlebar, lights, control, field, menu, tooltip, scrollbar, radius, shadow |
| Car frames (round CAR, CC1 / G1 D4) | titlebar stops, window body, lights, radius |
| Cyberpear (CD1 G3) and the glass/Art Déco spin-offs | the same keys, their own values in their own token file |

**Where the values come from** (`src` on each block): SK1 a = the approved Alumínio title bar, buttons and controls
(lifted from `sk1.py` `Look('a')`); SK3 = the calendar popup frame (B); W = the 15 approved widget drafts 'a' (shapes;
their colours follow SK1); SC1 = new in pack SC1 (answered 2026-12-01 15:48); SC2 = top bar tone, waiting for the user.

**Rules**
- Derive, don't store: hover, pressed, disabled, inactive and 2× are computed by the rules under `derive`, never written.
- Open choices are never kept here as `options`: pack SC1's top bar (A, darker) and Dock (B Vidro fumê) are in `color.topbar` /
  `color.dock`; pack SC2 (top bar tone 1 or 2) changes `color.topbar.stops`/`highlight` only.
- A new part adds its keys here first, with `src`; then the drawing code reads them.
- Units: px at 1× (1280×800). Colours are `#rrggbb`; alphas 0–1 except `shadow.*.alpha` (0–255).
