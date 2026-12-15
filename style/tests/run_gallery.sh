#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# run_gallery.sh <Style> <out.png> — (SCRIPT=<other .py> runs that instead of gallery.py, same fresh config) offscreen gallery with a fresh config (never the user's): Skeuopear colours + Ubuntu.
set -eu
source "$(dirname "$0")/../../tests/lib/own-scope.sh"; own_scope "$@"  # own scope, stopped on exit: no leftover daemons
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
PREFIX=${SKEUOPEAR_STYLE_PREFIX:-$HOME/.cache/R1E/prefix}; FONTS=${SKEUOPEAR_FONTS:-$HOME/.cache/R1E/fonts}
cfg=$(mktemp -d); trap 'rm -rf "$cfg"' EXIT
mkdir -p "$cfg/data/color-schemes"; ln -s "$FONTS" "$cfg/data/fonts"; cp "$REPO/style/data/SkeuopearDark.colors" "$cfg/data/color-schemes/"
{ echo "[General]"; echo "ColorScheme=SkeuopearDark"; echo "font=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  echo "fixed=Ubuntu Mono,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"; echo "menuFont=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  echo "toolBarFont=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"; echo "smallestReadableFont=Ubuntu,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  echo "[Icons]"; echo "Theme=breeze-dark"; echo "[KDE]"; echo "widgetStyle=$1"
  sed -n '/^\[Colors:/,$p' "$REPO/style/data/SkeuopearDark.colors"; } > "$cfg/kdeglobals"
XDG_CONFIG_HOME=$cfg XDG_DATA_HOME=$cfg/data QT_PLUGIN_PATH=$PREFIX/lib64/qt6/plugins QT_QPA_PLATFORM=offscreen \
  QT_QPA_PLATFORMTHEME=${THEME-kde} QT_STYLE_OVERRIDE=$1 QT_SCALE_FACTOR=${SCALE:-1} dbus-run-session -- ${WRAP:-} python3 "${SCRIPT:-$HERE/gallery.py}" "$2"
