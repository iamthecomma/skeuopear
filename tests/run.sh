#!/bin/bash
# Test harness: runs every check inside the image, as a fresh user.  Results (renders, diffs, logs, report) in OUTDIR.
#   tests/run.sh IMAGE [OUTDIR] [--update-golden]
#   IMAGE e.g. localhost/skeuopear:dev or ghcr.io/iamthecomma/skeuopear:testing
# Checks: 1 no-Apple-art scan of the repo · 2 fresh-user defaults · 3 offscreen widget gallery vs tests/golden ·
#         4 nested KWin (starts, decoration = ours, Skeuopear effects/scripts load, screenshot) · 5 C++ components load
#         on the image's Qt · 6 GTK 3 + GTK 4 title-bar button images for a fresh user · 7 nested shell: a fresh user's
#         first desktop (KWin + plasmashell, layout from the default global theme, Dock/desktop/Spotlight units, Spotlight
#         open, lock greeter; screenshots, 0 script errors) · 8 top-bar battery: battery B reverted, stock tray battery + existing-account update script (tests/battery_bar.sh).
#         · 9 wheel changes a value control only after a click (R3W) · 10 the image itself ships python3-pyside6 on
#         its own Qt (R3Y) · 11 short stop timeouts for plasmalogin + plasmashell (FRZ2, BUGS P2-3 b)
#         · 12 an existing user's Folder View desktop: `skeuopear-shell on` switches it, icons drawn once (DUP1, BUGS P2-4)
#         · 13 update slices · 14 old settings move into skeuopearrc by kconf_update, Mac Features renders (FEAT1).  Exit = number of failed checks.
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
# --init: catatonit as pid 1 reaps orphans. Without it, kded6 (bluedevil) asks D-Bus for org.bluez.obex ~60 times a second
# (no Bluetooth in a container), every obexd exits and stays a zombie of the container's pid 1: ~19 000 in 5 min (R2T
# 2026-12-17). With --pids-limit=-1 those zombies filled the whole user session's task cap (user-1000.slice, ~20 000) on
# the 2015 and nothing in the session could fork for ~6 min. A finite limit keeps any leak inside the container.
run() { $PODMAN run --rm --init --pids-limit=8192 "${DRI[@]}" --security-opt label=disable -v "$REPO:/repo:ro" -v "$OUT:/out" localhost/skeuopear-test:latest "$@"; }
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
run bash -c "python3 /repo/tests/fresh_user.py >/dev/null; mkdir -p /out/battery; chown skeutest /out/battery; \
  timeout -k 10 300 runuser -u skeutest -- env $U /repo/tests/battery_bar.sh / /out/battery" > "$OUT/battery.txt" 2>&1 \
  && note "ok   8 top-bar battery B reverted (no widget, stock battery shown, update script)" \
  || { note "FAIL 8 top-bar battery B revert (battery/, battery.txt)"; fails=$((fails+1)); }
# 9 R3W: the wheel changes a slider/spin box/combo box only after a click (Qt Widgets, Qt Quick style, Plasma components, GTK 3)
run bash -c "python3 /repo/tests/fresh_user.py >/dev/null; mkdir -p /out/wheel; chown skeutest /out/wheel; \
  timeout -k 10 300 runuser -u skeutest -- env $U python3 /repo/tests/wheel_focus.py --json /out/wheel/wheel_focus.json \
  && timeout -k 10 200 runuser -u skeutest -- env $U python3 /repo/tests/wheel_focus_gtk.py --json /out/wheel/wheel_focus_gtk.json" \
  > "$OUT/wheel_focus.txt" 2>&1 && note "ok   9 wheel changes controls only after a click" \
  || { note "FAIL 9 wheel focus (wheel_focus.txt)"; fails=$((fails+1)); }
# 10 R3Y: the image itself (no test layer, which adds packages) ships PySide6 on the Qt our plugins were built against
$PODMAN run --rm --security-opt label=disable -v "$REPO:/repo:ro" "$IMAGE" /repo/tests/pyside6_check.sh > "$OUT/pyside6.txt" 2>&1 \
  && note "ok  10 image ships PySide6 ($(grep -m1 -o 'PySide6 [0-9.]* on Qt [0-9.]*' "$OUT/pyside6.txt"), qtbase = built-against)" \
  || { note "FAIL 10 PySide6 in the image (pyside6.txt)"; fails=$((fails+1)); }
cat "$OUT/pyside6.txt"
# 11 FRZ2: the image itself cuts the 40-45 s shutdown waits (plasmalogin + a switched-away plasmashell ignore SIGTERM) to 5 s
$PODMAN run --rm --security-opt label=disable -v "$REPO:/repo:ro" "$IMAGE" /repo/tests/stop_timeouts.sh > "$OUT/stop_timeouts.txt" 2>&1 \
  && note "ok  11 stop timeouts 5 s (plasmalogin.service, user plasma-plasmashell.service; drop-ins parse)" \
  || { note "FAIL 11 stop timeouts (stop_timeouts.txt)"; fails=$((fails+1)); }
# 12 DUP1 (BUGS P2-4): an existing user's Folder View desktop + skeuopear-desktop = icons twice; the image's skeuopear-shell
$PODMAN run --rm --security-opt label=disable -v "$REPO:/repo:ro" "$IMAGE" /repo/tests/desktop_switch.sh > "$OUT/desktop_switch.txt" 2>&1 \
  && note "ok  12 Folder View desktop switched by skeuopear-shell on, desktop icons gated (desktop_switch.txt)" \
  || { note "FAIL 12 Folder View desktop switch (desktop_switch.txt)"; fails=$((fails+1)); }
# 13 UPD1/UPD2: updates (rpm-ostreed/bootc/flatpak helper, Discover + notifier for every account) in a low-priority top-level slice
$PODMAN run --rm --security-opt label=disable -v "$REPO:/repo:ro" "$IMAGE" /repo/tests/updates/slices_check.sh > "$OUT/update_slices.txt" 2>&1 \
  && note "ok  13 update slices top-level, drop-ins point at them, Discover ids unchanged (update_slices.txt)" \
  || { note "FAIL 13 update slices (update_slices.txt)"; fails=$((fails+1)); }
# 14 FEAT1: ONE settings file — old keys move into skeuopearrc through kconf_update; Mac Features starts on every section
$PODMAN run --rm --security-opt label=disable -v "$REPO:/repo:ro" "$IMAGE" /repo/tests/settings_migrate.sh > "$OUT/settings_migrate.txt" 2>&1 \
  && note "ok  14 settings migrate into skeuopearrc (kconf_update), Mac Features renders (settings_migrate.txt)" \
  || { note "FAIL 14 settings migration / Mac Features (settings_migrate.txt)"; fails=$((fails+1)); }
cat "$OUT/settings_migrate.txt"
# 15 FEAT2: Mac Features › Status — red dot + notice only on a failed image build, "Use the Previous Image" = one
#    `rpm-ostree rollback` through a stub (never the real one), ci-watch writes the status file from a fake badge
$PODMAN run --rm --security-opt label=disable -v "$REPO:/repo:ro" "$IMAGE" /repo/tests/features_status.sh > "$OUT/features_status.txt" 2>&1 \
  && note "ok  15 Mac Features Status: failure dot/notice, previous image via stub rollback (features_status.txt)" \
  || { note "FAIL 15 Mac Features Status (features_status.txt)"; fails=$((fails+1)); }
cat "$OUT/features_status.txt"
note "failed checks: $fails"
exit $fails
