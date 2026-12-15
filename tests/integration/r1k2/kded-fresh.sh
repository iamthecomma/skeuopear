#!/bin/bash
# R1K2 tests 1 + 3 (+ 8's config half): a FRESH user (throwaway HOME) whose only defaults are image-style files
# reached through XDG_CONFIG_DIRS / XDG_DATA_DIRS (stand-ins for /etc/xdg and /usr/share), then KDE's kded6 (gtkconfig)
# runs headless on a private bus, like at a first login. Records what it writes over our defaults.
# usage: kded-fresh.sh <outdir> [skel]     skel = pre-create ~/.config/gtk-4.0/gtk.css with one @import (as /etc/skel would)
# Nothing outside <outdir> is written; run it inside a systemd-run unit so everything kded starts dies with the unit.
set -u
out=$1; skel=${2:-}; HERE=$(cd "$(dirname "$0")" && pwd); U=$HOME; REPO=$(cd "$HERE/../../.." && pwd)
rm -rf "$out"; mkdir -p "$out"; W=$(cd "$out" && pwd)/w
mkdir -p "$W/home" "$W/etc-xdg/gtk-3.0" "$W/etc-xdg/gtk-4.0" "$W/share/themes"
cp -r "$HERE/theme-standin/Skeuopear" "$W/share/themes/"
for v in 3 4; do printf '[Settings]\ngtk-theme-name=Skeuopear\ngtk-application-prefer-dark-theme=true\n' > "$W/etc-xdg/gtk-$v.0/settings.ini"; done
printf '[General]\nColorScheme=BreezeDark\n\n[KDE]\nwidgetStyle=Skeuopear\n' > "$W/etc-xdg/kdeglobals"
printf '[org.kde.kdecoration2]\nButtonsOnLeft=XIA\nButtonsOnRight=\nlibrary=org.kde.skeuopear\ntheme=\n' > "$W/etc-xdg/kwinrc"
if [ -n "$skel" ]; then mkdir -p "$W/home/.config/gtk-4.0"
  echo "@import url(\"file://$W/share/themes/Skeuopear/gtk-4.0/libadwaita.css\");" > "$W/home/.config/gtk-4.0/gtk.css"; fi
echo "user-db:r1k2" > "$W/dconf-profile"
export HOME=$W/home XDG_CONFIG_HOME=$W/home/.config XDG_DATA_HOME=$W/home/.local/share XDG_CACHE_HOME=$W/home/.cache
export XDG_CONFIG_DIRS=$W/etc-xdg:/etc/xdg XDG_DATA_DIRS=$W/share:/usr/local/share:/usr/share DCONF_PROFILE=$W/dconf-profile
export QT_QPA_PLATFORM=offscreen QT_FORCE_STDERR_LOGGING=1 QT_PLUGIN_PATH=${SKEUOPEAR_PLUGIN_PATH:-$U/.cache/R1D/prefix/lib64/qt6/plugins}
export SKEUOPEAR_FRAME_RECIPES_DIR="$REPO/frame/recipes"
unset WAYLAND_DISPLAY DISPLAY
(cd "$W/home" && find . -type f | sort) > "$out/before.txt"
dbus-run-session -- bash -c '
  kded6 > "$0/kded.log" 2>&1 & K=$!
  sleep 12
  gsettings get org.gnome.desktop.interface gtk-theme > "$0/gsettings.txt" 2>&1
  gsettings get org.gnome.desktop.wm.preferences button-layout >> "$0/gsettings.txt" 2>&1
  kill $K' "$out"
(cd "$W/home" && find . -type f | sort) > "$out/after.txt"
for f in gtk-3.0/settings.ini gtk-4.0/settings.ini gtk-4.0/gtk.css gtk-3.0/gtk.css; do
  echo "== ~/.config/$f"; cat "$W/home/.config/$f" 2>/dev/null || echo "(absent)"; done > "$out/result.txt"
cat "$out/gsettings.txt" >> "$out/result.txt"
echo done
