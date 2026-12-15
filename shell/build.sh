#!/bin/bash
# Build one shell program in the build image (shell/build-image/Containerfile, made when missing), through heavy-run.
#   shell/build.sh dock|spotlight|desktop|delete-helper|keyremap   ->  shell/<x>/build/   (full log: shell/<x>/build/build.log)
# The inner script is a file in the mounted folder: heavy-run/podman mangle "${PIPESTATUS[0]}" passed inline.
# JOBS=<n> (default 2) caps compile jobs: on the 2015 a memory half stops at 2.5 GB, ninja's default (nproc+2) can pass it.
set -euo pipefail
here=$(dirname "$(realpath "$0")")
img=localhost/r1i-shell-build:45
podman image exists "$img" || heavy-run podman build -t "$img" "$here/build-image"
d=${1:?program folder}
mkdir -p "$here/$d/build"
cat > "$here/$d/build/.inner.sh" <<'IN'
set -o pipefail
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_INSTALL_PREFIX=/usr > build/cmake.log 2>&1 || { tail -40 build/cmake.log; exit 1; }
cmake --build build > build/build.log 2>&1; rc=$?
grep -E "error|FAILED|^ninja: build stopped" -A4 build/build.log | head -60
exit $rc
IN
heavy-run podman run --rm -e CMAKE_BUILD_PARALLEL_LEVEL="${JOBS:-2}" -v "$here/$d:/src:Z" -w /src "$img" bash build/.inner.sh
