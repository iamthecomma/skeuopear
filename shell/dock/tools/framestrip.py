#!/usr/bin/env python3
"""Frame captures (dock/tools/capture.py: NNNN.png + frames.txt "index ms") → a review strip, an animated GIF and the
measured timing of the motion (first and last frame that differ from the one before).

    python3 macdock/tools/framestrip.py FRAMEDIR OUT_STEM [--every MS] [--scale 0.4] [--title TEXT]
      → OUT_STEM-strip.png (frames every MS ms from the first change, time stamped), OUT_STEM.gif (real timing, played
        once then held), and the timing on stdout
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load(d):
    rows = [l.split() for l in open(os.path.join(d, "frames.txt")) if l.strip() and not l.startswith("#")]
    return [(os.path.join(d, f"{int(i):04d}.png"), float(t)) for i, t, *_ in rows]


def changed(a, b, share=0.002):
    # the Dock's column (its click feedback, breathing lights) and the menu bar's clock are not the motion measured
    a, b = a[30:, 70:], b[30:, 70:]
    return (np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2) > 12).mean() > share


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames")
    ap.add_argument("out")
    ap.add_argument("--every", type=float, default=60)
    ap.add_argument("--scale", type=float, default=0.3)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    fr = load(a.frames)
    imgs = [np.asarray(Image.open(p).convert("RGB")) for p, _ in fr]
    moving = [i for i in range(1, len(imgs)) if changed(imgs[i - 1], imgs[i])]
    # the motion starts with the first frame where a real part of the screen changes (not a pressed icon or a cursor)
    big = [i for i in moving if changed(imgs[i - 1], imgs[i], 0.01)]
    if big:
        moving = [i for i in moving if i >= big[0]]
    if not moving:
        print("no motion")
        return
    first, last = moving[0] - 1, moving[-1]
    t0 = fr[first][1]
    print(f"motion: frame {first} → {last}, {fr[last][1] - t0:.0f} ms (capture {len(fr)} frames, "
          f"{len(fr) / ((fr[-1][1] - fr[0][1]) / 1000):.0f} fps)")

    # the strip: every MS ms from the first change to the end, plus the last frame
    picks, nxt = [], t0
    for i in range(first, last + 1):
        if fr[i][1] >= nxt:
            picks.append(i)
            nxt = fr[i][1] + a.every
    if picks[-1] != last:
        picks.append(last)
    w, h = Image.open(fr[0][0]).size
    tw, th = int(w * a.scale), int(h * a.scale)
    cols = min(4, len(picks))
    rows = (len(picks) + cols - 1) // cols
    pad, lab = 10, 22
    top = 34 if a.title else 0
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, top + rows * (th + lab + pad) + pad), (30, 31, 34))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(os.path.expanduser("~/.local/share/fonts/Inter/Inter-Regular.ttf"), 15)
        big = ImageFont.truetype(os.path.expanduser("~/.local/share/fonts/Inter/Inter-SemiBold.ttf"), 18)
    except OSError:
        font = big = ImageFont.load_default()
    if a.title:
        d.text((pad, 8), a.title, fill=(235, 235, 235), font=big)
    for k, i in enumerate(picks):
        x = pad + (k % cols) * (tw + pad)
        y = top + pad + (k // cols) * (th + lab + pad)
        sheet.paste(Image.open(fr[i][0]).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 3), f"{fr[i][1] - t0:.0f} ms", fill=(220, 220, 220), font=font)
    sheet.save(a.out + "-strip.png", optimize=True)

    # the GIF at real speed (GIF timing is in 10 ms steps), a still before and after
    gw, gh = int(w * 0.5), int(h * 0.5)
    seq = list(range(max(0, first - 3), min(len(fr), last + 2)))
    frames = [Image.open(fr[i][0]).convert("RGB").resize((gw, gh), Image.LANCZOS) for i in seq]
    durs = []
    for k, i in enumerate(seq):
        nxt_t = fr[seq[k + 1]][1] if k + 1 < len(seq) else fr[i][1] + 1200
        durs.append(max(20, int(round((nxt_t - fr[i][1]) / 10) * 10)))
    durs[0] = 600
    frames[0].save(a.out + ".gif", save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True)
    print(a.out + "-strip.png", a.out + ".gif")


if __name__ == "__main__":
    main()
