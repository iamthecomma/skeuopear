#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# tests/devbuild/local.sh [component...] — build C++ components on a dev machine, in the Fedora 45 build container
# (Qt pinned to the host's: a plugin built against a newer Qt is refused by the running KWin/apps).
# Components: frame style scroll qtquick injector spaces maximise missioncontrol (default: frame style scroll qtquick). Tests built too
# (scroll: tst_skeuoscroll). Output: $OUT/<component>/{build,prefix} (default ~/.cache/skeuopear-build).
# Through heavy-run (low priority, the caller's half heavy slice) and one build at a time per machine
# ($LOCK, default ~/.cache/gradle-2015.lock). The container runs with --cgroups=disabled so its compilers stay inside
# heavy-run's scope (counted against the half's memory cap) instead of a separate libpod scope.
# Image: $IMAGE (default localhost/r1e-build = Fedora 45 + Qt 6.11.2 devel + KF6/KDecoration devel; see Containerfile).
set -eu
REPO=$(cd "$(dirname "$0")/../.." && pwd)
OUT=${OUT:-$HOME/.cache/skeuopear-build}; IMAGE=${IMAGE:-localhost/r1e-build}; LOCK=${LOCK:-$HOME/.cache/gradle-2015.lock}
JOBS=${JOBS:-2}
comps=${*:-frame style scroll qtquick}
for c in $comps; do
  case $c in
    frame) src=frame ;; style) src=style ;; scroll) src=scroll ;; qtquick) src=qtquick/scroll ;;
    injector) src=scroll/tests/injector ;;
    spaces) src=kwin/effects/skeuopear_spaces ;; maximise) src=kwin/effects/skeuopear_maximise ;;
    missioncontrol) src=kwin/effects/skeuopear_missioncontrol ;;
    *) echo "unknown component $c" >&2; exit 2 ;;
  esac
  mkdir -p "$OUT/$c/build" "$OUT/$c/prefix"
  echo "== $c ($src)"
  flock "$LOCK" heavy-run podman run --rm --cgroups=disabled -v "$REPO":/src:ro,z -v "$OUT/$c/build":/build:z \
    -v "$OUT/$c/prefix":/prefix:z "$IMAGE" bash -c "
      cmake -S /src/$src -B /build -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_INSTALL_PREFIX=/prefix \
        -DKDE_INSTALL_PLUGINDIR=lib64/qt6/plugins -DKDE_INSTALL_QTPLUGINDIR=lib64/qt6/plugins -DBUILD_TESTING=OFF \
        >/build/cmake.log 2>&1 || { tail -30 /build/cmake.log; exit 1; }
      cmake --build /build -j $JOBS >/build/build.log 2>&1; rc=\$?
      grep -cE 'warning:' /build/build.log | sed 's/^/warnings: /'
      grep -E 'error|FAILED' -A3 /build/build.log | head -40
      [ \$rc = 0 ] || exit \$rc
      cmake --install /build >/build/install.log 2>&1"
  echo "$c: ok -> $OUT/$c/prefix"
done
