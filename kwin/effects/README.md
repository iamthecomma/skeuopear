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
| Mission Control gesture | `skeuopear_missioncontrol` (2, C++, MC1) — 3-finger up/down drives KWin's own Overview states while the fingers move (1:1), release by position + speed; skeuopearrc `[Gestures] MissionControlFingers` | settle = Overview's own animation |
| Spaces rubber band | `skeuopear_spaces` (2, C++ like skeuopear_maximise) — past the first/last Space; KWin's own swipe does the switch | — |

**Reduce Motion** (MOTION1, pack D4/alone.4): one switch, `skeuopearrc [Motion] ReduceMotion` (default false,
`kwin/data/xdg/skeuopearrc`; Mac Features shows it). Every animation above becomes a short fade, 150 ms: Genie = the window
fades out/in in place; maximise (C++) = frame at its new size at once, old layout cross-fades out (both scale 1); zoom
(full screen/tile/B') = frame at its new size at once, new layout fades in over the app background, full screen also
fades the window in while the others fade (no slide); open/close = stock scale at 1.0/1.0/150 (a pure fade); desktop
switch = stock `fadedesktop` 150 ms instead of `slide`; fold/lift and the Spaces rubber band (it reads skeuopearrc itself) step aside; Launchpad (macdock) fades without its 115 %
zoom. Live: scripted effects cannot read skeuopearrc, so `/usr/libexec/skeuopear/motion-sync` (user units
`skeuopear-motion.path` on every skeuopearrc change + `skeuopear-motion.service` at login) mirrors it into kwinrc
(`[Effect-<id>] ReduceMotion`, the scale/fadedesktop keys, `[Plugins] slideEnabled/fadedesktopEnabled`), loads/unloads
slide/fadedesktop and calls `reconfigureEffect` (each effect reads the key at every start). On saves the user's own
values of those keys (`~/.local/state/skeuopear/reduce-motion.saved`); off puts them back and deletes the lines it wrote,
never with `kwriteconfig6 --delete` (its `[$d]` marker would hide /etc/xdg). Proof: `tests/motion/steps/reduce.sh`.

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
