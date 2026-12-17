# Plasma data

Plasma style (menu bar, Dock, popups; top-bar textures), colour scheme, look-and-feel, sounds, cursors, icons install layout. Generated from design/ by generators/.

Ladder rung: 1 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

Status: empty — layout only (RUN 1 groundwork).

## Top-bar battery B (`plasmoids/org.skeuopear.battery`, R3G)
Our own widget beside the tray; Plasma's Power and Battery applet is not modified, only hidden in the tray of the
new-user layout (generators/theme/parts/lnf.py), so a click on ours can open its popup. Existing accounts are not touched.

**Undo, per account:** `bash /usr/share/skeuopear/battery-b-undo.sh` (repo: `plasma/battery-b-undo.sh`) in the user's
Plasma session — removes the widget and sets the stock battery to "Always shown" in the tray (Plasma's default "when
relevant" hides it on AC at full charge / charge limit); a 2nd run changes nothing. By hand:
right-click the battery in the top bar → Remove; right-click the tray arrow → Configure System Tray → Entries → Power and
Battery → "Always shown". The `battery-*` icons come from the Skeuopear icon theme: another icon theme brings
back its own. CI check 8 (tests/battery_bar.sh) runs the script in a nested session and checks both effects.
