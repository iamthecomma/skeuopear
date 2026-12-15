# generators/ — build-time Python (imported)

Imported verbatim from the `tools/` folder of the predecessor theme repository (aluminium-theme, commit f874919,
2026-12-15), except `kde_inventory.py` (a one-machine inventory tool, not a generator). History stays there.

- `theme/` — part generators (colours, Plasma style, icons, cursors, sounds, wallpaper, look-and-feel; Kvantum and
  Aurorae parts are on their way out: the style/ and frame/ layers replace them). `theme/core.py`: `Tokens` (reads
  `design/tokens.json`), `Picks` (approved drafts).
- `drafts/` — code that draws every part from scratch (icons, glyphs, controls, sounds); `drafts/objects/` = one drawing each.
- `build.py` — the old one-shot global-theme build.

**Image path (R1B, 2026-12-15):** `image_build.py` runs the parts that need no private input (today `colors`, base
vendored in `vendor/base-dark.colors` by `vendor/refresh.py`); `NOT_YET` in it lists what the others still need.

**build.py not wired to this layout yet**: `build.py` still expects the old tree
(`tools/`, `drafts/`, `selection/`, `art/` at the repository root) and two sibling checkouts used as build inputs
(base colour scheme / Plasma style generators at a pinned commit, and the no-Apple-art checker). Public CI cannot read
private siblings, so those inputs must become files in this repository or be dropped before the image build moves here.
