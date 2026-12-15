#!/bin/bash
# R1K2: a hidden nested KWin (+Xwayland) as a FRESH user (throwaway HOME) with image-style defaults reached through
# XDG_CONFIG_DIRS / XDG_DATA_DIRS: our frame (org.kde.skeuopear, R1D), our style (Skeuopear, R1E), BreezeDark colours,
# GTK theme name Skeuopear (stand-in theme), Mac button order. kded6 runs (gtkconfig), then each scenario line
# "name|seconds|command" is started, screenshotted (kw.py) after <seconds>, and its own process group is killed.
# usage: nested.sh <outdir> <scenario file>     knobs: SKEL=1 (skel @import in gtk-4.0/gtk.css), GSET_THEME=<name>
# (gsettings gtk-theme, as a gschema override would), FPDIR=<dir> (FLATPAK_USER_DIR), NOKDEGLOBALS_STYLE=1.
# Run inside a systemd-run unit (go.sh): the unit's end kills everything this started. Nothing of the user's is read
# or written except the Flatpak user installation when FPDIR points at it.
set -u
out=$1; scen=$2; HERE=$(cd "$(dirname "$0")" && pwd); U=$HOME   # the real HOME: R1D/R1E builds + downloads live in $U/.cache
REPO=$(cd "$HERE/../../.." && pwd)
rm -rf "$out"; mkdir -p "$out"; out=$(cd "$out" && pwd); W=$out/w
mkdir -p "$W/home/.config" "$W/home/.local/share" "$W/etc-xdg/gtk-3.0" "$W/etc-xdg/gtk-4.0" "$W/share/themes"
cp -r "$HERE/theme-standin/Skeuopear" "$W/share/themes/"
for v in 3 4; do printf '[Settings]\ngtk-theme-name=Skeuopear\ngtk-application-prefer-dark-theme=true\n' > "$W/etc-xdg/gtk-$v.0/settings.ini"; done
{ printf '[General]\nColorScheme=BreezeDark\n\n'; [ -z "${NOKDEGLOBALS_STYLE:-}" ] && printf '[KDE]\nwidgetStyle=Skeuopear\n\n'
  sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors; } > "$W/etc-xdg/kdeglobals"
printf '[org.kde.kdecoration2]\nButtonsOnLeft=XIA\nButtonsOnRight=\nlibrary=org.kde.skeuopear\ntheme=\n' > "$W/etc-xdg/kwinrc"
if [ -n "${SKEL:-}" ]; then mkdir -p "$W/home/.config/gtk-4.0"
  echo "@import url(\"file://$W/share/themes/Skeuopear/gtk-4.0/libadwaita.css\");" > "$W/home/.config/gtk-4.0/gtk.css"; fi
ln -s "$U/.cache/R1D/fonts" "$W/home/.local/share/fonts"
echo "user-db:r1k2" > "$W/dconf-profile"
export HOME=$W/home XDG_CONFIG_HOME=$W/home/.config XDG_DATA_HOME=$W/home/.local/share XDG_CACHE_HOME=$W/home/.cache
export XDG_CONFIG_DIRS=$W/etc-xdg:/etc/xdg XDG_DATA_DIRS=$W/share:/usr/local/share:/usr/share DCONF_PROFILE=$W/dconf-profile
export QT_PLUGIN_PATH=${SKEUOPEAR_PLUGIN_PATH:-$U/.cache/R1D/prefix/lib64/qt6/plugins:$U/.cache/R1E/prefix/lib64/qt6/plugins}
export SKEUOPEAR_FRAME_RECIPES_DIR="$REPO/frame/recipes" SKEUOPEAR_FRAME_RECIPE=skeuopear
[ -n "${FPDIR:-}" ] && export FLATPAK_USER_DIR=$FPDIR
export R=$HERE U SOCK=r1k2-$$ KWIN_LOG=$out/kwin.log OUT=$out SCEN=$scen KW=$HERE/kw.py GSET_THEME=${GSET_THEME:-}
unset WAYLAND_DISPLAY DISPLAY
dbus-run-session -- env QT_FORCE_STDERR_LOGGING=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --xwayland \
  --width 1440 --height 900 --socket "$SOCK" --no-lockscreen --exit-with-session "$HERE/inner.sh" >"$KWIN_LOG" 2>&1
echo "done $out"
