#!/bin/bash
# Test harness: runs every check inside the image, as a fresh user.  Results (renders, diffs, logs, report) in OUTDIR.
#   tests/run.sh IMAGE [OUTDIR] [--update-golden]
#   IMAGE e.g. localhost/skeuopear:dev or ghcr.io/iamthecomma/skeuopear:testing
# Checks: 1 no-Apple-art scan of the repo · 2 fresh-user defaults · 3 offscreen widget gallery vs tests/golden ·
#         4 nested KWin (starts, decoration, Skeuopear effects/scripts load, screenshot).  Exit = number of failed checks.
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
run() { $PODMAN run --rm "${DRI[@]}" --security-opt label=disable -v "$REPO:/repo:ro" -v "$OUT:/out" localhost/skeuopear-test:latest "$@"; }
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
note "failed checks: $fails"
exit $fails
