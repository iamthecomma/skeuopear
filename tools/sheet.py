#!/usr/bin/env python3
"""Contact sheet: sheet.py OUT.png COLS SCALE frame1.png frame2.png ...  (labels = file names)"""
import sys
from PIL import Image, ImageDraw
out, cols, sc = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert("RGB") for f in fs]
w, h = int(ims[0].width * sc), int(ims[0].height * sc)
rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (cols * w, rows * (h + 14)), "#000")
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * w, (i // cols) * (h + 14)
    S.paste(im.resize((w, h), Image.LANCZOS), (x, y + 14)); ImageDraw.Draw(S).text((x + 4, y + 1), "/".join(f.split("/")[-2:]), fill="#ccc")
S.save(out); print(out, S.size)
