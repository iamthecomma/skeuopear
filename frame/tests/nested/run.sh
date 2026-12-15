#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1D: one variant in a hidden nested KWin. run.sh <recipe name|breeze> <outdir>. Fresh config, nothing from the
# user's desktop read or written; kills only its own KWin (S2). Called by go.sh through systemd-run.
# Plugin: $SKEUOPEAR_FRAME_PREFIX (default tests/devbuild/local.sh output); fonts: $SKEUOPEAR_FONTS (Ubuntu);
# GTK 3 settings: $SKEUOPEAR_FRAME_GTKCFG (cfg/ written by frame/tests/gtk.sh; skipped when absent).
set -u
source "$(dirname "$0")/../../../tests/lib/own-scope.sh"; own_scope "$@"  # own scope, stopped on exit: no leftover daemons
v=$1; out=$2; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd); C=$HOME/.cache/R1D
PREFIX=${SKEUOPEAR_FRAME_PREFIX:-$HOME/.cache/skeuopear-build/frame/prefix}; FONTS=${SKEUOPEAR_FONTS:-$C/fonts}
GTKCFG=${SKEUOPEAR_FRAME_GTKCFG:-$C/gtk/cfg}
mkdir -p "$out"; cfg=$(mktemp -d -p "${XDG_RUNTIME_DIR:-/tmp}" skeuo-frame-cfg.XXXX)
{ echo "[General]"; echo "ColorScheme=BreezeDark"; sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors; } > "$cfg/kdeglobals"
if [ "$v" = breeze ]; then printf '[org.kde.kdecoration2]\nlibrary=org.kde.breeze\ntheme=Breeze\n' > "$cfg/kwinrc"
else printf '[org.kde.kdecoration2]\nlibrary=org.kde.skeuopear\ntheme=\n' > "$cfg/kwinrc"; fi
mkdir -p "$cfg/data"; ln -s "$FONTS" "$cfg/data/fonts"
if [ -d "$GTKCFG/gtk-3.0" ]; then cp -r "$GTKCFG/gtk-3.0" "$cfg/"; printf "[Settings]\ngtk-application-prefer-dark-theme=true\n" >> "$cfg/gtk-3.0/settings.ini"; fi
export XDG_DATA_HOME=$cfg/data XDG_CONFIG_HOME=$cfg VARIANT=$v QT_PLUGIN_PATH=$PREFIX/lib64/qt6/plugins
export SKEUOPEAR_FRAME_RECIPES_DIR="$REPO/frame/recipes" SKEUOPEAR_FRAME_RECIPE=$v
# FRAME_ETC=<recipe> (R2F): no $SKEUOPEAR_FRAME_RECIPE; the choice comes only from a system frame.json in
# $XDG_CONFIG_DIRS (a temp stand-in for /etc/xdg), so the cascade is what picks it.
if [ -n "${FRAME_ETC:-}" ]; then
  mkdir -p "$cfg/etc/skeuopear"; printf '{"recipe": "%s"}\n' "$FRAME_ETC" > "$cfg/etc/skeuopear/frame.json"
  unset SKEUOPEAR_FRAME_RECIPE; export XDG_CONFIG_DIRS=$cfg/etc
fi
export SKEUOPEAR_FRAME_TIMING=1 SKEUOPEAR_FRAME_DUMP=$out SOCK=r1d-$$ KWIN_LOG=$out/kwin.log
dbus-run-session -- bash -c '
  QT_FORCE_STDERR_LOGGING=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1440 --height 900 \
    --socket "$SOCK" --no-lockscreen >"$KWIN_LOG" 2>&1 &
  export KWIN_PID=$!
  for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.1; done
  export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland
  unset SKEUOPEAR_FRAME_TIMING SKEUOPEAR_FRAME_DUMP
  python3 "$0" "$1"; rc=$?
  awk "{print \$14+\$15}" /proc/$KWIN_PID/stat > "$1/kwin-cpu-ticks.txt" 2>/dev/null  # RVK: KWin CPU (llvmpipe = render cost)
  kill $KWIN_PID 2>/dev/null; sleep 0.5; kill -9 $KWIN_PID 2>/dev/null
  exit $rc' "$HERE/${DRIVER:-driver.py}" "$out"
rc=$?
grep -i -E "skeuopear|kdecoration|plugin" "$out/kwin.log" | grep -v paint-timing | head -5 | cut -c1-200
rm -rf "$cfg"; exit $rc
