#!/usr/bin/env python3
"""sheet.py OUT.png COLS LABEL=PNG ... : contact sheet, each shot scaled to 480 px wide with a label (Dark)."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, cols, items = sys.argv[1], int(sys.argv[2]), [a.split("=", 1) for a in sys.argv[3:]]
W = 480; ims = []
for lab, p in items:
    im = Image.open(p).convert("RGB"); im = im.resize((W, int(im.height * W / im.width))); ims.append((lab, im))
H = max(i.height for _, i in ims) + 26; rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (cols * (W + 10) + 10, rows * (H + 10) + 10), "#1a1a1c"); d = ImageDraw.Draw(S)
try: f = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", 15)
except Exception: f = ImageFont.load_default()
for n, (lab, im) in enumerate(ims):
    x, y = 10 + (n % cols) * (W + 10), 10 + (n // cols) * (H + 10)
    d.text((x + 2, y + 3), lab, fill="#e8e8e8", font=f); S.paste(im, (x, y + 24))
S.save(out); print(out, S.size)
