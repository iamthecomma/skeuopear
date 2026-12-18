# Plasma data

Plasma style (menu bar, Dock, popups; top-bar textures), colour scheme, look-and-feel, sounds, cursors, icons install layout. Generated from design/ by generators/.

Ladder rung: 1 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

Status: empty — layout only (RUN 1 groundwork).

## Top-bar battery (battery B reverted 2026-12-18)
The R3G widget `org.skeuopear.battery` is gone (user 2026-12-18: he wanted only an icon, not a widget that moved the
tray). The bar shows Plasma's own Power and Battery applet in the tray, "Always shown", drawn with the Skeuopear
`battery-*` icons (generators/theme/parts/_battery.py, tray_placeholders.py). Existing accounts: the Plasma update script
`updates/skeuopear-battery-b-undo.js` (installed to plasma/shells/org.kde.plasma.desktop/contents/updates/) runs once at
the next plasmashell start; `battery-b-undo.sh` does the same by hand. CI check 8 (tests/battery_bar.sh).
