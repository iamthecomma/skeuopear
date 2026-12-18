# Window frame

KDecoration3 plugin `org.kde.skeuopear` (C++, own code on Breeze's plugin structure) + frame recipes (JSON:
per-corner shape, bar, materials, buttons, shadow, ornaments in the shared shadow). New look = new recipe; new code
only when a recipe can't express it. Replaces Aurorae. Recipe format: `recipes/README.md`.

Ladder rung: 2 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

## Build (prototype, RUN 1)
Needs kdecoration-devel, kf6-kcoreaddons-devel, qt6-qtbase-devel, extra-cmake-modules, C++20. The Qt the plugin is
built against must not be newer than the running KWin's Qt (Qt refuses newer plugins): on Kinoite build in a Fedora
container pinned to the host's Qt (`dnf --disablerepo=updates qt6-qtbase-devel` when updates is ahead).

    cmake -S frame -B build -G Ninja -DKDE_INSTALL_PLUGINDIR=lib64/qt6/plugins && cmake --build build

## What KWin does for us (public KDecoration3 API, no patching)
- `setBorderRadius(BorderRadius(tl, tr, br, bl))`: KWin clips the window content to the four corner radii, so the
  frame can round the bottom corners with no bottom border.
- `setBorderOutline(...)`: the 1 px hairline just outside the window.
- `setBlurRegion(...)` + `setOpaque(false)`: blur behind translucent bars.
- `DecorationShadow` (9-slice): one image per recipe and state, shared by every window; ornaments drawn into its corners.
- KDE's gtkconfig (kded) creates standalone buttons through our plugin factory and writes them as GTK 3/4 title-bar
  assets (needs the Breeze GTK theme or our GTK layer importing `window_decorations.css`).

## User settings (skeuopearrc)
`[Frame] TopCornerRadius` / `BottomCornerRadius` (px, 0–24, 0 = square corners) in `~/.config/skeuopearrc` (defaults may
come from `/etc/xdg/skeuopearrc`). A missing key keeps the recipe's radius (Skeuopear: 4/4). They apply to every recipe and
reach open windows within ~0.1 s, whether written through KConfig (`kwriteconfig6 --notify --file skeuopearrc --group Frame
--key TopCornerRadius 8`, the Settings UI) or by a plain file edit: the plugin watches the file as well as KConfig's notify
(a notify alone was lost now and then, R2F) and applies back-to-back writes as one change. Maximised windows stay square.
Recipes with `corners.user: false` (konsole-crt) keep their own radii.

## Recipe choice (frame.json)
`skeuopear/frame.json` `{"recipe": "<name or path>", "apps": {...}}` is read along the config cascade: `$XDG_CONFIG_DIRS`
(`/etc/xdg/skeuopear/frame.json`, the image's default) first, then `~/.config/skeuopear/frame.json`, whose keys win
(`apps` maps merge app by app). `$SKEUOPEAR_FRAME_RECIPE` beats both (tests).

## Window buttons
No tooltips on the window buttons (decided): KDecoration asks KWin for one on every hover; the plugin cancels it.

## Per-app frames
`recipes/per-app.json` picks a recipe by KWin's window class when the frame is created (see recipes/README.md).
Shipped: Konsole → `konsole-crt` (review 2 R2-4, case A: beige monitor case, title on the case, 5 px sunk bezel, chin
with vents + power LED; borders stay when maximised, full screen has no frame; inactive = greyer case, LED off).

## Green button = full screen (SPACES1 2026-12-18)
As on the Mac: a left click on green = full screen; Option(Alt)-click = maximise; middle/right click = KWin's vertical /
horizontal maximise; a double click on the title bar = maximise (KWin's `TitlebarDoubleClickCommand`, pinned in
kwin/data/xdg/kwinrc). KDecoration3 has no full-screen request and KWin's `MaximizeButtonLeftClickCommand` has no
full-screen value (nested probe on 6.8.4), so `src/button.cpp` asks the KWin script `skeuopear-fullscreen` over D-Bus
(asynchronous: KWin answers itself) to invoke its shortcut "Skeuopear Full Screen: green button", which full-screens the
window under the pointer. Script switched off -> green falls back to maximise. Nested check: `tests/spaces/green.sh`.

## Status
Prototype (R1D, 2026-12-15): Skeuopear recipe (generated from tokens), 4 round corners, wild recipes (ornaments,
translucency), corners lab. Not yet: config module, app-menu/other buttons, recipe switching without restarting KWin for open windows, HiDPI shadows.
