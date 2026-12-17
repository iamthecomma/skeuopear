#!/bin/bash
# Test harness: runs every check inside the image, as a fresh user.  Results (renders, diffs, logs, report) in OUTDIR.
#   tests/run.sh IMAGE [OUTDIR] [--update-golden]
#   IMAGE e.g. localhost/skeuopear:dev or ghcr.io/iamthecomma/skeuopear:testing
# Checks: 1 no-Apple-art scan of the repo · 2 fresh-user defaults · 3 offscreen widget gallery vs tests/golden ·
#         4 nested KWin (starts, decoration = ours, Skeuopear effects/scripts load, screenshot) · 5 C++ components load
#         on the image's Qt · 6 GTK 3 + GTK 4 title-bar button images for a fresh user · 7 nested shell: a fresh user's
#         first desktop (KWin + plasmashell, layout from the default global theme, Dock/desktop/Spotlight units, Spotlight
#         open, lock greeter; screenshots, 0 script errors) · 8 wheel changes a value control only after a click (R3W).  Exit = number of failed checks.
set -u
PODMAN=${PODMAN:-podman}   # CI: PODMAN="sudo podman"
IMAGE=${1:?image}; OUT=${2:-results}; UPD=${3:-}
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(dirname "$HERE")
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); fails=0; : > "$OUT/summary.txt"
note() { echo "$1" | tee -a "$OUT/summary.txt"; }
$PODMAN build -q -f "$HERE/Containerfile" --build-arg IMAGE="$IMAGE" -t localhost/skeuopear-test:latest "$HERE" >/dev/null \
  || { note "FAIL build test layer"; exit 9; }
# a GPU render node, when there is one (CI loads vgem), lets the nested KWin composite and screenshot
DRI=(); if ls /dev/dri/renderD* >/dev/null 2>&1; then DRI=(--device /dev/dri); [[ $PODMAN == *sudo* ]] || DRI+=(--group-add keep-groups); fi
run() { $PODMAN run --rm --pids-limit=-1 "${DRI[@]}" --security-opt label=disable -v "$REPO:/repo:ro" -v "$OUT:/out" localhost/skeuopear-test:latest "$@"; }
python3 -I "$HERE/no_foreign_art.py" "$REPO" > "$OUT/art.txt" && note "ok   1 art scan" || { note "FAIL 1 art scan (art.txt)"; fails=$((fails+1)); }
run python3 /repo/tests/fresh_user.py > "$OUT/fresh_user.json" && note "ok   2 fresh-user defaults" \
  || { note "FAIL 2 fresh-user defaults (fresh_user.json)"; fails=$((fails+1)); }
G=""; [ "$UPD" = "--update-golden" ] && G="--update"
run bash -c "python3 /repo/tests/fresh_user.py >/dev/null; mkdir -p /out/gallery; chown skeutest /out/gallery; \
  cp -r /repo/tests/golden /tmp/golden; runuser -u skeutest -- python3 /repo/tests/gallery.py --out /out/gallery --golden /tmp/golden $G; \
  r=\$?; [ -n '$G' ] && cp /tmp/golden/*.png /out/gallery/ ; exit \$r" > "$OUT/gallery.txt" 2>&1 \
  && note "ok   3 widget gallery" || { note "FAIL 3 widget gallery (gallery/)"; fails=$((fails+1)); }
if [ -n "$G" ]; then cp "$OUT"/gallery/{buttons,inputs,views}.png "$HERE/golden/" && note "     goldens updated: review, then commit"; fi
run bash -c "python3 /repo/tests/fresh_user.py >/dev/null; mkdir -p /out/kwin; chown skeutest /out/kwin; \
  runuser -u skeutest -- /repo/tests/nested_kwin.sh /out/kwin" > "$OUT/kwin.txt" 2>&1 \
  && note "ok   4 nested KWin" || { note "FAIL 4 nested KWin (kwin/, kwin.txt)"; fails=$((fails+1)); }
# the test user's real HOME (runuser keeps root's): KConfig, gtkconfig and the asset script write there
U='HOME=$(getent passwd skeutest | cut -d: -f6)'
run bash -c "python3 /repo/tests/fresh_user.py >/dev/null; runuser -u skeutest -- env $U python3 /repo/tests/components_check.py" \
  > "$OUT/components.json" 2> "$OUT/components.log" && note "ok   5 components load (style, Qt Quick, shell, plugins)" \
  || { note "FAIL 5 components (components.json)"; fails=$((fails+1)); }
run bash -c "python3 /repo/tests/fresh_user.py >/dev/null; mkdir -p /out/gtk; chown skeutest /out/gtk; \
  runuser -u skeutest -- env $U /repo/tests/gtk4_assets.sh /out/gtk" > "$OUT/gtk.txt" 2>&1 \
  && note "ok   6 GTK 3 + GTK 4 title-bar images" || { note "FAIL 6 GTK title-bar images (gtk.txt, gtk/)"; fails=$((fails+1)); }
run bash -c "python3 /repo/tests/fresh_user.py >/dev/null; mkdir -p /out/shell; chown skeutest /out/shell; \
  timeout -k 10 360 runuser -u skeutest -- env $U /repo/tests/nested_shell.sh /out/shell" > "$OUT/shell.txt" 2>&1 \
  && note "ok   7 nested shell (fresh user's first desktop)" || { note "FAIL 7 nested shell (shell/, shell.txt)"; fails=$((fails+1)); }
# 8 R3W: the wheel changes a slider/spin box/combo box only after a click (Qt Widgets, Qt Quick style, Plasma components, GTK 3)
run bash -c "python3 /repo/tests/fresh_user.py >/dev/null; mkdir -p /out/wheel; chown skeutest /out/wheel; \
  timeout -k 10 300 runuser -u skeutest -- env $U python3 /repo/tests/wheel_focus.py --json /out/wheel/wheel_focus.json \
  && timeout -k 10 200 runuser -u skeutest -- env $U python3 /repo/tests/wheel_focus_gtk.py --json /out/wheel/wheel_focus_gtk.json" \
  > "$OUT/wheel_focus.txt" 2>&1 && note "ok   8 wheel changes controls only after a click" \
  || { note "FAIL 8 wheel focus (wheel_focus.txt)"; fails=$((fails+1)); }
note "failed checks: $fails"
exit $fails
