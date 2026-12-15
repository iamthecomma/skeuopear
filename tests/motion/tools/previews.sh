#!/bin/bash
# 60 fps offscreen frames of every scene (real shaders) -> animated WebP (50 %), hold 0.4 s at both ends.
#   tools/previews.sh OUTDIR
set -euo pipefail
T="$(dirname "$(realpath "$0")")"; out=$(realpath -m "$1"); mkdir -p "$out"
declare -A N=([genie]=31 [genie-left]=31 [unminimize]=31 [maximize]=16 [restore]=16 [maximize-late]=16 [sheet]=18 [fold]=29)
for s in "${!N[@]}"; do
  QT_QPA_PLATFORM=offscreen python3 "$T/offrender.py" "$s" "$out/frames/$s" "${N[$s]}" | tee -a "$out/gpu.txt"
  python3 - "$out/frames/$s" "$out/$s.webp" <<'PY'
import sys, glob
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + "/*.png")); ims = [Image.open(f).convert("RGB").resize((640, 400), Image.LANCZOS) for f in fs]
seq = [ims[0]] * 24 + ims + [ims[-1]] * 24
seq[0].save(sys.argv[2], save_all=True, append_images=seq[1:], duration=1000 // 60, loop=0, quality=80)
PY
done
ls -la "$out"/*.webp | awk '{print $5, $9}'
