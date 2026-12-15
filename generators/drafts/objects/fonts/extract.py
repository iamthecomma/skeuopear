"""Write letters_inter.json: Inter Bold capital/digit outlines as path data (letters.py v3 reads it, no font needed at run time).

Run once (needs PySide6 + Inter-Bold.ttf):  python3 -m drafts.objects.fonts.extract [path/to/Inter-Bold.ttf]
Inter is © The Inter Project Authors, SIL Open Font License 1.1 (OFL-Inter.txt beside this file). Only the outlines of the
characters below are stored, as plain path data, cap height = 100 units, baseline at y = 100, y down.
"""
from __future__ import annotations
import json
import os
import sys

CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789?+-.&#_/!:@%*=()<>,'$"


def main():
    from PySide6.QtGui import QGuiApplication, QRawFont, QPainterPath
    app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.local/share/fonts/Inter/Inter-Bold.ttf")
    rf = QRawFont(src, 1000)
    cap = rf.capHeight()
    k = 100.0 / cap
    out = {"font": "Inter Bold", "license": "SIL OFL 1.1 (OFL-Inter.txt)", "cap": 100, "glyphs": {}}
    for ch in CHARS:
        gi = rf.glyphIndexesForString(ch)[0]
        adv = rf.advancesForGlyphIndexes([gi])[0].x() * k
        p = rf.pathForGlyph(gi)
        d, i, n = [], 0, p.elementCount()
        r = lambda v: round(v, 2)
        while i < n:
            e = p.elementAt(i)
            x, y = e.x * k, e.y * k + 100          # pathForGlyph: baseline at y = 0, y down
            if e.type == QPainterPath.ElementType.MoveToElement:
                if d:
                    d.append("Z")
                d.append(f"M{r(x)} {r(y)}")
                i += 1
            elif e.type == QPainterPath.ElementType.LineToElement:
                d.append(f"L{r(x)} {r(y)}")
                i += 1
            else:
                c2, c3 = p.elementAt(i + 1), p.elementAt(i + 2)
                d.append(f"C{r(x)} {r(y)} {r(c2.x * k)} {r(c2.y * k + 100)} {r(c3.x * k)} {r(c3.y * k + 100)}")
                i += 3
        if d:
            d.append("Z")
        br = p.boundingRect()
        out["glyphs"][ch] = {"adv": round(adv, 2), "x0": round(br.left() * k, 2) if d else 0.0,
                             "x1": round(br.right() * k, 2) if d else round(adv, 2), "d": "".join(d)}
    out["glyphs"][" "] = {"adv": round(rf.advancesForGlyphIndexes(rf.glyphIndexesForString(" "))[0].x() * k, 2),
                          "x0": 0.0, "x1": 0.0, "d": ""}
    dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "letters_inter.json")
    with open(dst, "w") as fh:
        json.dump(out, fh, separators=(",", ":"))
    print(dst, len(out["glyphs"]), "glyphs")


if __name__ == "__main__":
    main()
