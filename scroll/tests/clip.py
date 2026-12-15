#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R1F2: a clip + contact sheet from a minimal-platform frame dump (QT_DEBUG_BACKINGSTORE flushes, timed by mtime).
clip.py <frames dir> <out stem> [from_s to_s] -> <stem>.webm (real timing, 2x slowed: frames are sparse there) and
<stem>-sheet.png (8 evenly timed frames, 400 px wide each). Same window size frames only (the settled window)."""
import glob, os, subprocess, sys
from PIL import Image
d, stem = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(d + '/*.png'), key=os.path.getmtime)
big = max(Image.open(f).size for f in fs)
fs = [f for f in fs if Image.open(f).size == big]
t0 = os.path.getmtime(fs[0]); ts = [os.path.getmtime(f) - t0 for f in fs]
a, b = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0, ts[-1])
sel = [(f, t) for f, t in zip(fs, ts) if a <= t <= b]
with open(stem + '.txt', 'w') as o:
    for i, (f, t) in enumerate(sel):
        nxt = sel[i + 1][1] if i + 1 < len(sel) else t + 0.1
        o.write(f"file '{os.path.abspath(f)}'\nduration {max(0.02, (nxt - t) * 2):.3f}\n")
    o.write(f"file '{os.path.abspath(sel[-1][0])}'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', stem + '.txt', '-vf',
                'scale=640:-2,format=yuv420p', '-r', '30', '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '40', stem + '.webm'], check=True)
os.remove(stem + '.txt')
pick = [sel[round(i * (len(sel) - 1) / 7)] for i in range(8)]
w = 400; h = round(big[1] * w / big[0])
sheet = Image.new('RGB', (w * 4, h * 2), 'black')
for i, (f, t) in enumerate(pick):
    sheet.paste(Image.open(f).convert('RGB').resize((w, h)), ((i % 4) * w, (i // 4) * h))
sheet.save(stem + '-sheet.png')
print(f"{stem}: {len(sel)} frames over {sel[-1][1]-sel[0][1]:.1f} s; sheet frames at " + ", ".join(f"{t:.2f}" for _, t in pick))
