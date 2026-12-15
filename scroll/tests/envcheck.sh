#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1F2: does a global QT_QUICK_CONTROLS_STYLE=org.kde.skeuopear reach KWin's and plasmashell's QML? Hidden nested
# KWin started WITH the variable (as environment.d would give the session), QML_IMPORT_TRACE on; Overview shortcut
# triggered (KWin QML effect); plasmashell started inside for 25 s. Fresh config; kills only its own processes (S2).
set -u
source "$(dirname "$0")/../../tests/lib/own-scope.sh"; own_scope "$@"  # own scope, stopped on exit: no leftover daemons
out=$1; mkdir -p "$out"; out=$(cd "$out" && pwd)
[ -z "${R1F2_OWN_BUS:-}" ] && exec env R1F2_OWN_BUS=1 dbus-run-session -- "$0" "$@"
C=$HOME/.cache/R1F2; t=$(mktemp -d -p "$C" env.XXXX); mkdir -p "$t/config" "$t/data" "$t/cache"
export XDG_CONFIG_HOME=$t/config XDG_DATA_HOME=$t/data XDG_CACHE_HOME=$t/cache QT_FORCE_STDERR_LOGGING=1 QML_IMPORT_TRACE=1
export QT_QUICK_CONTROLS_STYLE=org.kde.skeuopear QML_IMPORT_PATH=$C/qprefix/lib64/qt6/qml SOLID_FAKEHW=/dev/null
SOCK=r1f2env-$$
KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1280 --height 800 --socket "$SOCK" --no-lockscreen >"$out/kwin.log" 2>&1 &
KW=$!
for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.1; done
sleep 4
WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland timeout 30 plasmashell --no-respawn >"$out/plasmashell.log" 2>&1 &
PS=$!
sleep 18
for s in Overview "Walk Through Windows" "ShowDesktopGrid"; do
  qdbus org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut "$s" >>"$out/shortcuts.log" 2>&1; sleep 2; done
sleep 4
kill $PS 2>/dev/null; sleep 1; kill -9 $PS 2>/dev/null
kill $KW 2>/dev/null; sleep 0.5; kill -9 $KW 2>/dev/null
rm -rf "$t"
for f in kwin plasmashell; do
  n=$(grep -a -c 'QQmlImportDatabase' "$out/$f.log"); s=$(grep -a -c -i 'org.kde.skeuopear\|org/kde/skeuopear' "$out/$f.log")
  c=$(grep -a -c 'QtQuick.Controls' "$out/$f.log"); echo "$f: $n import-trace lines, $c mention QtQuick.Controls, $s mention org.kde.skeuopear"
done
