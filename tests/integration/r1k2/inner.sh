#!/bin/bash
# R1K2: runs inside the nested KWin session (kwin_wayland --exit-with-session); see nested.sh.
export QT_QPA_PLATFORM=wayland
echo "WAYLAND_DISPLAY=$WAYLAND_DISPLAY DISPLAY=${DISPLAY:-}" > "$OUT/session.txt"
# the private bus was started before KWin: give dbus-activated services (portals) the session's display
dbus-update-activation-environment WAYLAND_DISPLAY DISPLAY QT_QPA_PLATFORM XDG_CONFIG_DIRS XDG_DATA_DIRS
mkdir -p "$XDG_CONFIG_HOME"; printf '[General]\nLastSeenVersion=9.9.9\n' > "$XDG_CONFIG_HOME/plasma-welcomerc"  # no Welcome Center
kded6 >"$OUT/kded.log" 2>&1 &
sleep 6
[ -n "$GSET_THEME" ] && gsettings set org.gnome.desktop.interface gtk-theme "$GSET_THEME"
gsettings get org.gnome.desktop.interface gtk-theme >> "$OUT/session.txt"
while IFS="|" read -r name secs cmd; do
  case "$name" in ""|\#*) continue;; esac
  setsid bash -c "$cmd" >"$OUT/$name.log" 2>&1 & pg=$!
  sleep "$secs"
  python3 "$KW" shot "$OUT/$name.png" >/dev/null 2>"$OUT/$name.shot.err" || echo "shot failed: $name" >> "$OUT/errors.txt"
  kill -- -$pg 2>/dev/null; sleep 1; kill -9 -- -$pg 2>/dev/null; sleep 1
done < "$SCEN"
exit 0
