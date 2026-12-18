"""Pointers (Xcursor theme "<id>-cursors"): the approved SK2 'a' Alumínio set, drawn by theme/cursor_art.py: the 18
pointers SK2 drew and, since ART1 (2026-12-18, SK2 sozinho.4 "follow path a"), the 6 it did not (help, context-menu, cell,
grab, grabbing, vertical-text), which until then were cut out of the Theme Drafts preview strip (draft_frames, kept for
any cursor part not in SK2). Every X name of a part (drafts manifest "names") is
written: the part's own name as a file, the others as links to it.
Owner: round SKEUOPEAR. Holds: the X name -> drawing map below. Never: Apple pointer art.
Xcursor format: libXcursor's file layout (header 'Xcur', table of contents, one image chunk per size and frame,
ARGB premultiplied, little endian); written here because xcursorgen is not on this machine (Kinoite, no toolbox needed)."""
import os, re, struct, tempfile
from pathlib import Path
from PIL import Image
from ._paint import magick

ORDER = 40
PURPOSE = "pointers (SK2 Alumínio, 24 drawn in code)"
SIZES = (24, 32, 48, 64)          # nominal sizes: 1x default 24, HiDPI 48; 32/64 for "large pointer" settings
SK2 = {"default": "arrow", "pointer": "link", "text": "text", "wait": "wait", "progress": "progress",
       "ns-resize": "ns", "ew-resize": "ew", "nwse-resize": "nwse", "nesw-resize": "nesw", "col-resize": "col",
       "row-resize": "row", "move": "move", "crosshair": "crosshair", "not-allowed": "not-allowed", "copy": "copy",
       "alias": "alias", "zoom-in": "zoom-in", "zoom-out": "zoom-out",
       # ART1 2026-12-18: the 6 SK2 did not draw, now drawn in the a set too (were cut from the drafts strip: flat, no shadow)
       "help": "help", "context-menu": "context-menu", "cell": "cell", "grab": "grab", "grabbing": "grabbing",
       "vertical-text": "vertical-text"}
ANIMATED = {"wait", "progress"}
# hotspots of the draft glyphs, in their 24-unit box (the strip draws each glyph at translate(14 8) scale(2))
DRAFT_HOT = {"help": (5, 4), "context-menu": (5, 4), "cell": (12, 12), "grab": (12, 12), "grabbing": (12, 12),
             "vertical-text": (12, 12)}


def xcursor(frames):
    """frames: list of (nominal, PIL RGBA image, (xhot, yhot), delay_ms) -> bytes."""
    hdr, toc, chunks = 16, [], []
    pos = hdr + 12 * len(frames)
    for nominal, im, (hx, hy), delay in frames:
        w, h = im.size
        px = bytearray()
        for r, g, b, a in im.getdata():          # premultiplied ARGB, little-endian uint32
            px += struct.pack("<I", (a << 24) | ((r * a // 255) << 16) | ((g * a // 255) << 8) | (b * a // 255))
        chunk = struct.pack("<IIIIIIIII", 36, 0xfffd0002, nominal, 1, w, h, min(hx, w - 1), min(hy, h - 1), delay) + bytes(px)
        toc.append(struct.pack("<III", 0xfffd0002, nominal, pos)); chunks.append(chunk); pos += len(chunk)
    return b"Xcur" + struct.pack("<III", hdr, 0x10000, len(frames)) + b"".join(toc) + b"".join(chunks)


def sk2_frames(name):
    from .. import cursor_art as A
    out = []
    n = A.FRAMES["a"] if name in ANIMATED else 1
    for N in SIZES:
        for i in range(n):
            im, hot = A.render("a", SK2[name], N, i / n)
            out.append((N, im, hot, A.FRAME_MS["a"] if n > 1 else 0))
    return out


def draft_frames(f: Path, part: str):
    """The glyph alone out of a Theme Drafts preview strip: the two sheet backgrounds dropped, the dark-half glyph's
    24-unit box (translate(14 8) scale(2) = 48 strip units) as the viewBox; rendered by librsvg (ImageMagick), which
    draws the strip's blur filters like Atelier's preview does."""
    s = f.read_text()
    s = re.sub(r'<rect width="200" height="64"[^>]*/>', "", s, count=1)
    s = re.sub(r'<rect x="100" width="100" height="64"[^>]*/>', "", s, count=1)
    s = re.sub(r'width="200" height="64" viewBox="0 0 200 64"', 'width="48" height="48" viewBox="14 8 48 48"', s, count=1)
    if 'viewBox="14 8 48 48"' not in s:
        raise RuntimeError(f"{f}: not a Theme Drafts cursor strip (layout changed?)")
    out = []
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "g.svg"; src.write_text(s)
        for N in SIZES:
            png = Path(td) / f"{N}.png"
            magick("-background", "none", "-density", 96 * N / 48, f"svg:{src}", "-resize", f"{N}x{N}!", out=f"png32:{png}")
            im = Image.open(png).convert("RGBA")
            hx, hy = DRAFT_HOT[part]
            out.append((N, im, (round(hx * N / 24), round(hy * N / 24)), 0))
    return out


def build(ctx):
    rel = f"icons/{ctx.id}-cursors"
    d = ctx.build / rel / "cursors"; d.mkdir(parents=True, exist_ok=True)
    made = []
    for p in ctx.picks.of_kind("cursor"):
        part = p["part"]
        if part in SK2:
            frames = sk2_frames(part)
        else:
            got = ctx.picks.approved(p)
            if got is None:
                ctx.notes.append(f"pointer {part}: not approved, inherits Breeze")
                continue
            frames = draft_frames(got[1], part)
        main = p["names"][0]
        (d / main).write_bytes(xcursor(frames))
        for alias in p["names"][1:]:
            (d / alias).unlink(missing_ok=True); os.symlink(main, d / alias)
        made.append(part)
    (ctx.build / rel / "index.theme").write_text(
        f"[Icon Theme]\nName={ctx.name} pointers\nComment=Skeuopear's Alumínio pointers ({ctx.license})\nInherits=breeze_cursors\n")
    ctx.notes.append(f"pointers: {len(made)} parts, sizes {', '.join(map(str, SIZES))}")
    ctx.defaults.append(("[kcminputrc][Mouse]", {"cursorTheme": f"{ctx.id}-cursors"}))
    return [rel]
