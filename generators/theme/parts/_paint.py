"""Shared pixel helpers for the part modules (PIL): token gradients, the title-bar grain, rounded masks, PNG data URIs, and
the one way a part renders an SVG with ImageMagick (magick()).
Holds no colours: every colour comes in as an argument read from ctx.T."""
import base64, io, random, subprocess
from PIL import Image, ImageDraw
from ..core import hex_rgb

_grain = {}

# ImageMagick stamps every PNG it writes with a tIME chunk and date:create / date:modify / date:timestamp text (the
# input's mtime and the clock), so two builds of one commit differed in bytes with identical pixels and Atelier's
# `ownlook why` could never vouch for wallpapers/Skeuopear (round SKEUOPEAR SV4 FOUND, fixed by SW). Leaving those chunks
# out at the writer keeps the output a function of the drawing alone; tools/theme/test_repro.py guards it.
NO_DATES = ("-define", "png:exclude-chunks=date,time")


def magick(*ops, out):
    """Run ImageMagick with ops (input first) and write out (a 'png24:/png32:' prefixed path is fine): byte-identical for
    the same input on every build. Every part renders SVGs through here, never with its own magick command."""
    subprocess.run(["magick", *map(str, ops), *NO_DATES, str(out)], check=True)


def grain_tile(T):
    """texture.grain: random +-white_max white / +-black_max black alpha per px, tile px square, seeded (same noise as the
    SK1/SC1 sketches, so the theme's metal matches the board)."""
    g = T("texture.grain")
    key = (g["tile"], g["white_max"], g["black_max"], g["seed"])
    if key not in _grain:
        rnd = random.Random(g["seed"]); n = g["tile"]
        im = Image.new("RGBA", (n, n)); px = im.load()
        for y in range(n):
            for x in range(n):
                v = rnd.uniform(-1, 1)
                px[x, y] = (255, 255, 255, int(v * g["white_max"])) if v > 0 else (0, 0, 0, int(-v * g["black_max"]))
        _grain[key] = im
    return _grain[key]


def vgrad(w, h, stops, alpha=255):
    """Evenly spaced token stops top -> bottom."""
    cols = [hex_rgb(s) for s in stops]; n = len(cols) - 1 or 1
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1) * n; i = min(int(t), n - 1) if n else 0; f = t - i
        a, b = cols[i], cols[min(i + 1, len(cols) - 1)]
        d.line((0, y, w, y), fill=tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3)) + (alpha,))
    return im


def hgrad(w, h, stops, alpha=255):
    return vgrad(h, w, stops, alpha).rotate(90, expand=True).transpose(Image.FLIP_TOP_BOTTOM)


def add_grain(im, T, opacity, scale=1):
    """Tile the grain over im (scale = device px per 1x px: the grain stays one device px fine, like the sketches)."""
    tile = grain_tile(T)
    if opacity < 1:
        a = tile.getchannel("A").point(lambda v: int(v * opacity)); tile = tile.copy(); tile.putalpha(a)
    layer = Image.new("RGBA", im.size)
    for y in range(0, im.height, tile.height):
        for x in range(0, im.width, tile.width):
            layer.paste(tile, (x, y))
    keep = im.getchannel("A")
    out = Image.alpha_composite(im, layer); out.putalpha(keep)
    return out


def rgba(h, a=1.0):
    return hex_rgb(h) + (round(255 * a),)


def uri(im):
    b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def svg_doc(els, w, h):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            + "\n".join(els) + "\n</svg>\n")
