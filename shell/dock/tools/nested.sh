#!/bin/bash
# The standalone Dock in a nested, invisible Plasma (tools/test-shell.sh): the throwaway config first gets the
# Dock's launchers imported from this desktop's Plasma Dock (macdock --import), then the Plasma Dock panel is removed
# from it (what the hand-over, D4, will do), the nested shell starts with only the menu bar, and macdock starts.
#
#   macdock/tools/nested.sh STEPS.sh OUTDIR
#
# STEPS.sh gets test-shell.sh's helpers (shot, ptr, key, pause) plus:
#   dock [ARGS]        start macdock (the build in macdock/build) in the nested session, log in OUTDIR/macdock.log
#   frames NAME SECS [X Y W H]   capture an area at up to 60 fps into OUTDIR/NAME/ (dock/tools/capture.py)
#   capwait            wait for the captures
#   app DESKTOPID      launch an app as the Dock would (gtk-launch-like, through kioclient? no: KIO via the Dock is
#                      tested by clicking; this starts it directly with its .desktop Exec, for windows to exist)
# Environment: DOCKBIN=path (default macdock/build/macdock), SKIN=mountainlion|pearluminium,
#   KEEP_PLASMA_DOCK=1 (leave the Plasma Dock panel in place: the hand-over test removes it itself)
set -euo pipefail
here=$(dirname "$(realpath "$0")")
root=$(realpath "$here/../..")
steps=$(realpath "${1:?usage: nested.sh STEPS.sh OUTDIR}")
out=$(realpath -m "${2:?}")
mkdir -p "$out"
bin=$(realpath "${DOCKBIN:-$here/../build/macdock}")
grant=$(mktemp -d)
wrap=$(mktemp --suffix=.sh)
prep=$(mktemp --suffix=.sh)
trap 'rm -rf "$grant" "$wrap" "$prep"' EXIT

# KWin hands its window-management protocol only to programs whose .desktop file (Exec = the binary's path) asks for
# it: the real install does the same with ~/.local/share/applications/org.fedoramountainlion.macdock.desktop.
# The binary is copied (its path must hold no spaces for Exec) together with the capture's own Python.
mkdir -p "$grant/applications" "$grant/bin"
cp "$bin" "$grant/bin/macdock"
cp "$(readlink -f /usr/bin/python3)" "$grant/bin/dock-capture-python"
cat > "$grant/applications/org.fedoramountainlion.macdock.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Dock
NoDisplay=true
Exec=$grant/bin/macdock
X-KDE-Wayland-Interfaces=org_kde_plasma_window_management,org_kde_plasma_activation_feedback
EOF
printf '[Desktop Entry]\nType=Application\nName=Dock capture (test)\nNoDisplay=true\nExec=%s\nX-KDE-DBUS-Restricted-Interfaces=org.kde.KWin.ScreenShot2\n' \
  "$grant/bin/dock-capture-python" > "$grant/applications/dock-capture.desktop"
# test apps (TEST_APPS=1): one that takes 9 s before its window, one that quits without a window
cat > "$grant/applications/macdock-test-slow.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Slow App (test)
Icon=accessories-text-editor
Exec=sh -c 'sleep 9; exec kwrite'
EOF
cat > "$grant/applications/macdock-test-fail.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Broken App (test)
Icon=applications-science
Exec=sh -c 'sleep 2; exit 1'
EOF
export XDG_DATA_DIRS="$grant:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"
export GRANT=$grant CAPTURE=$root/dock/tools/capture.py

cat > "$prep" <<'PREP'
# launchers from the real Plasma Dock config (copied into $cfg), then the Plasma Dock panel goes away
XDG_CONFIG_HOME="$cfg" "$GRANT/bin/macdock" --import > "$cfg/macdock-import.txt"
if [ "${TEST_APPS:-}" = 1 ]; then
  l=$(kreadconfig6 --file "$cfg/macdockrc" --group General --key launchers)
  kwriteconfig6 --file "$cfg/macdockrc" --group General --key launchers "$l,macdock-test-slow,macdock-test-fail"
fi
cp "$cfg/macdockrc" "$OUTDIR_PREP/macdockrc.start" 2>/dev/null || true
[ "${KEEP_PLASMA_DOCK:-}" = 1 ] || python3 - "$cfg/plasma-org.kde.plasma.desktop-appletsrc" <<'PY'
import re, sys
p = sys.argv[1]; t = open(p).read()
docks = [c for c, body in re.findall(r"^\[Containments\]\[(\d+)\]\n((?:(?!\[).*\n)*)", t, re.M)
         if "location=5" in body and "plugin=org.kde.panel" in body]
out, skip = [], False
for line in t.splitlines(keepends=True):
    if line.startswith("["):
        skip = any(line.startswith(f"[Containments][{c}]") for c in docks)
    if not skip:
        out.append(line)
open(p, "w").write("".join(out))
print("removed Dock panel containment(s):", docks)
PY
PREP

cat > "$wrap" <<'WRAP'
CAPS=""
dock() { MACDOCK_DUMP=1 "$GRANT/bin/macdock" "$@" ${SKIN:+--skin $SKIN} >>"$OUT/macdock.log" 2>&1 & DOCKPID=$!; }
# where a place is now: "pos ID" prints "X Y" (from the Dock's last position dump)
pos() { grep "macdock-pos $1 " "$OUT/macdock.log" | tail -1 | awk '{print $(NF-1), $NF}'; }
# click / right-click / hover a place by its id
on() { local p; p=$(pos "$2"); [ -n "$p" ] || { echo "no place $2"; return 0; }; ptr "$1" $p; }
frames() { "$GRANT/bin/dock-capture-python" "$CAPTURE" "$OUT/$1" "$2" ${3:-0} ${4:-0} ${5:-640} ${6:-800} >>"$OUT/capture.log" 2>&1 & CAPS="$CAPS $!"; }
capwait() { for p in $CAPS; do wait $p 2>/dev/null || true; done; CAPS=""; }
. "$STEPS_REAL"
capwait
WRAP
export STEPS_REAL=$steps PREP=$prep OUTDIR_PREP=$out
# KDE's own log rules, plus the Dock's qInfo lines
export QT_LOGGING_RULES="${QT_LOGGING_RULES:-qml=true;js=true}"
NESTED_SOCK="${NESTED_SOCK:-noite-D1}" "$root/tools/test-shell.sh" "$wrap" "$out"
