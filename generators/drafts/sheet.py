"""Labelled contact sheets of draft SVGs for review packs (Atelier › Reviews): cards at the Atelier size (128 px) on the
Dark background, a caption under each, optional row titles. Used for clash cards, before/after pictures of parts a kit
change redrew, and style-library overviews.

    cd tools && QT_QPA_PLATFORM=offscreen python3 -m drafts.sheet OUT.png PART[:a,b|@r3] ... [--cols 6] [--px 128] [--title T]

PART alone = every current design; PART:a,c = those designs; PART@r3 = the designs kept in that history round
(drafts/icons/PART/r3, see drafts.history). From Python: `sheet(cards, out, cols, px, title)` with
cards = [(svg_path_or_None, caption)] (None = an empty slot, a caption-only row break).
"""
from __future__ import annotations
import json, sys
from pathlib import Path

DRAFTS = Path(__file__).resolve().parents[2] / "drafts"
BG, CARD, TEXT, DIM = "#1e1f22", "#2a2c30", "#e6e6e6", "#9aa0a6"


def cards_for(spec: str) -> list[tuple[Path, str]]:
    man = json.loads((DRAFTS / "manifest.json").read_text())
    name, rnd = spec.split("@", 1) if "@" in spec else (spec, "")
    name, _, ds = name.partition(":")
    p = next((x for x in man["parts"] if x["part"] == name), None)
    if p is None:
        raise SystemExit(f"no part {name}")
    if rnd:
        h = next((h for h in p.get("history", []) if h["dir"].endswith("/" + rnd)), None)
        if h is None:
            raise SystemExit(f"{name}: no history {rnd}")
        files, titles, tag = h["files"], h.get("titles") or man.get("variants", {}), f" ({rnd})"
    else:
        files, titles, tag = p.get("files", {}), p.get("titles") or man.get("variants", {}), ""
    want = [d for d in ds.split(",") if d] or sorted(files)
    return [(DRAFTS / files[v], f"{name} {v} · {titles.get(v, '')}{tag}") for v in want if v in files]


def sheet(cards: list[tuple[Path | None, str]], out: str, cols: int = 6, px: int = 128, title: str = "") -> str:
    from PySide6.QtCore import QByteArray, QRectF, Qt
    from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer
    QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    pad, cap = 14, 34
    cw, ch = px + 2 * pad + 40, px + 2 * pad + cap
    top = 44 if title else 10
    rows = (len(cards) + cols - 1) // cols
    img = QImage(cols * cw + 10, top + rows * ch + 10, QImage.Format.Format_ARGB32)
    img.fill(QColor(BG))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    if title:
        f = QFont("Noto Sans"); f.setPixelSize(18); f.setBold(True); p.setFont(f); p.setPen(QColor(TEXT))
        p.drawText(QRectF(14, 8, img.width() - 28, 30), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, title)
    f = QFont("Noto Sans"); f.setPixelSize(12)
    for i, (svg, caption) in enumerate(cards):
        x, y = 5 + (i % cols) * cw, top + (i // cols) * ch
        if svg is not None:
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(CARD))
            p.drawRoundedRect(QRectF(x + 4, y + 4, cw - 8, ch - 8), 10, 10)
            r = QSvgRenderer(QByteArray(Path(svg).read_bytes()))
            r.render(p, QRectF(x + (cw - px) / 2, y + pad, px, px))
        p.setFont(f); p.setPen(QColor(TEXT if svg is not None else DIM))
        p.drawText(QRectF(x + 8, y + pad + px + 2, cw - 16, cap), Qt.AlignmentFlag.AlignHCenter | Qt.TextFlag.TextWordWrap, caption)
    p.end()
    img.save(out)
    return out


def main(argv):
    cols, px, title, specs, it = 6, 128, "", [], iter(argv[1:])
    for a in it:
        if a == "--cols":
            cols = int(next(it))
        elif a == "--px":
            px = int(next(it))
        elif a == "--title":
            title = next(it)
        else:
            specs.append(a)
    cards = [c for s in specs for c in cards_for(s)]
    print(sheet(cards, argv[0], cols, px, title))


if __name__ == "__main__":
    main(sys.argv[1:])
