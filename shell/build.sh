#!/bin/bash
# Build one shell program in the build image (shell/build-image/Containerfile, made when missing), through heavy-run.
#   shell/build.sh dock|spotlight|desktop|delete-helper|keyremap   ->  shell/<x>/build/
set -euo pipefail
here=$(dirname "$(realpath "$0")")
img=localhost/r1i-shell-build:45
podman image exists "$img" || heavy-run podman build -t "$img" "$here/build-image"
d=${1:?program folder}
heavy-run podman run --rm -v "$here/$d:/src:Z" -w /src "$img" bash -c '
  cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_INSTALL_PREFIX=/usr >/dev/null &&
  cmake --build build 2>&1 | grep -E "error|FAILED|^ninja: build stopped" -A4 | head -60; exit ${PIPESTATUS[0]}'
