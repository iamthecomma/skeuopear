# Tiler tests (nested KWin)
`go.sh TAG DRIVER` takes the nested lease, starts a hidden `kwin_wayland --virtual` 1440×900 with a fresh config and the
tiler from `kwin/scripts/skeuopear-tiler`, runs DRIVER inside its session, writes screenshots + kwin.log to
`~/.cache/skeuopear-tiler-tests/runs/TAG`. Drivers: t1 placement 1–6 windows · t2 keys + per-desktop · t3 drag off/back ·
t4 glass overlay · t5 glass stacking, minimise, dialog, close · t6 unminimise without stretched contents · t7 R2K: off by
default, on per desktop, 1–7 windows (5th/6th halve the bottom quarters, 7th floats), on/off + layout across a KWin restart. t8 R3F: un-minimising into a full grid (6 tiled) floats
on top, with room it tiles again (verdict `t8-result.txt`).
`input.py` = fake pointer/keys (nested only), `kw.py` = KWin D-Bus (scripts, screenshots), `testwin.py` = test window
(grid + circles: stretched contents show as ellipses), `sheet.py` = contact sheet. Never run against the live desktop.
