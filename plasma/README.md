# Plasma data

Plasma style (menu bar, Dock, popups; top-bar textures), colour scheme, look-and-feel, sounds, cursors, icons install layout. Generated from design/ by generators/.

Ladder rung: 1 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

Status: empty — layout only (RUN 1 groundwork).

## Top-bar battery (battery B reverted 2026-12-18)
The R3G widget `org.skeuopear.battery` is gone (user 2026-12-18: he wanted only an icon, not a widget that moved the
tray). The bar shows Plasma's own Power and Battery applet in the tray, "Always shown", drawn with the Skeuopear
`battery-*` icons (generators/theme/parts/_battery.py, tray_placeholders.py). Existing accounts:
`/usr/libexec/skeuopear/pre-shell-layout` (image/rootfs) edits the layout file once, BEFORE plasmashell starts
(ExecStartPre drop-in 40-skeuopear-pre-shell-layout.conf); `battery-b-undo.sh` does the same by hand in a running session.
CI check 8 (tests/battery_bar.sh).

## Never ship Plasma update scripts that remove widgets (BOOT1 2026-12-18)
`updates/*.js` here are NOT installed any more. plasmashell runs contents/updates/*.js inside its startup; a
`widget.remove()` there leaves the widget in its panel's list of applets still loading (libplasma 6.8), the panel never
becomes "UI ready": no menu bar window, and the desktop folder view never loads its icons (first login after INST3).
The scripts stay as the reference logic (evaluated in a loaded session by tests/battery_bar.sh; tests/boot1/ reproduces
the hang). One-time layout migrations go in pre-shell-layout instead.
