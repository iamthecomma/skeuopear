# Skeuopear Motion

Window animations. JS/QML effects + GLSL for transforms; C++ only where a prototype proves the public route impossible.
Rule (user 2026-12-12): contents are never stretched (scale 1; cut and reveal, the frame moves).
Ladder: 0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program.

| Animation | How (rung) | Defaults |
|---|---|---|
| Open / close | stock `scale` with our values (1) — the RUN 1 `r1g_open` fork (OutBack overshoot, 144 ms close) was dropped (R1C5 2026-12-15) | `[Effect-scale]` InScale/OutScale 0.9, Duration 200 |
| Minimise / restore (Genie) | `skeuopear_genie` (2): genie.frag funnel toward the Dock icon, Dock on any edge | 320/264 ms |
| Maximise / restore | `skeuopear_maximise` (2, **C++**, see its README): old layout fades out and the new one appears, both at scale 1, frame grows; falls back to `skeuopear_zoom` B' when not loaded | 200/176 ms |
| Full screen / tile (and maximise without the C++ effect) | `skeuopear_zoom` (2): frame moves, title bar nine-sliced, body at scale 1 (cut and reveal), app background where the app has not drawn yet; maximise = new layout fades in (B'); full screen slides the other windows away (ease in-out, InOutSine, like Genie; maximise/tile start fast, OutCubic); the own Space itself = script `skeuopear-fullscreen` | 200/176/336 ms; kwinrc `[Effect-skeuopear_zoom] MaximiseFadeIn` |
| Desktop switch | stock `slide` + dark gap (1) | `[Effect-slide]` HorizontalGap 56, SlideBackground |
| Lift + Sheet, Fold | `skeuopear_lift`, `skeuopear_fold` (2) — experiments, off (user R2-10) | — |
| Spaces rubber band | `skeuopear_spaces` (2, C++ like skeuopear_maximise) — past the first/last Space; KWin's own swipe does the switch | — |

All durations go through `animationTime()`, so the global speed (System Settings → animation speed,
`kdeglobals [KDE] AnimationDurationFactor`) scales every one of them.
System defaults (which effects are on, the values above): `kwin/data/xdg/kwinrc`, installed as /etc/xdg/kwinrc keys. Not here any more: Mac Glide (fedora-mac-desktop
`effects/mac-glide`) stretches the middle band while the app has not drawn its new size → out (user 2026-12-12/review 2).
Exclusive groups (ANIM1 2026-12-18): our metadata carries KWin's `X-KWin-Exclusive-Category` — genie `minimize`,
maximise `maximize`, zoom `fullscreen` — so System Settings → Desktop Effects shows each with its stock rivals as
one choice; skeuopear_zoom also leaves maximise to stock `maximize` when a user picks it. Accounts made before that
can hold a stale `magiclampEnabled=true` (or any rival on, or a `[$d]` marker): `kwin/data/kconf_update/` drops those
lines once per account at the next login (kded6 → kconf_update), never writes a key, then unloads the rivals live.
Lab tools (nested harness, offscreen shader renders, frame times) and the speed "try it" desk: `tests/motion/`.
