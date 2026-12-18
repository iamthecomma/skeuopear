# KWin scripts

Window behaviour on KWin's public script API: Spaces, Zoom, exit button, tiler (KWin tiles, automatic placement, drag-off floats).

Ladder rung: 2 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

| Script | What | Default |
|---|---|---|
| `skeuopear-tiler` | automatic tiling on KWin's tiles; Meta+Shift+T | loaded, tiling off per desktop |
| `skeuopear-fullscreen` | green title-bar button = full screen (the frame plugin invokes its shortcut over D-Bus; acts on the window under the pointer); Meta+Ctrl+F = full screen on/off for the active window (the Mac's Ctrl+Cmd+F). Option-click green / double-click title = maximise (frame + kwinrc). **Own Space:** a normal window going full screen (any route) gets a desktop of its own right after its desktop, named after the app (+ invisible U+200B mark), KWin switches to it while the window stays put (on all desktops for the slide, then pinned); leaving/closing slides back and removes it; stale marked Spaces removed at start. | on |
| `skeuopear-overview-gesture` | 3-finger touchpad swipe up = Overview (again = Grid), down = back, as on the Mac; KWin's 4-finger up stays. Since MC1 the C++ effect `kwin/effects/skeuopear_missioncontrol` drives the Overview while the fingers move (1:1, release by position + speed); these swipe handlers step aside whenever it is loaded and stay as the fallback (fire on release past 10 % of KWin's 200-unit swipe). Steps aside when desktops have > 1 row (then KWin's 3-finger up/down = desktop above/below). Why: libinput reads 44 % of 4-finger ups as a pinch on the 2015 (TP1). | on; `skeuopearrc [Gestures] MissionControlFingers` (3/4/0; absent → old `ThreeFingerOverview`); `kwinrc [Desktops] Rows=1` |

Nested checks: own Space `… tests/spaces/space.sh <out>` (EFFECTS="skeuopear_zoom"); green button: `WHO=<id> NOGS= DESKTOPS=1 QT_PLUGIN_PATH=<frame build>/lib64/qt6/plugins tests/motion/tools/nested.sh tests/spaces/green.sh <out>`.
Nested check (no real swipes possible there): `WHO=<id> NOGS= tests/motion/tools/nested.sh tests/overview_gesture/steps.sh <out>`;
on real hardware: plan RUN2/TP2-USER-CHECK.md.
