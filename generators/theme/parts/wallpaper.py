"""Wallpaper package: the approved Theme Drafts wallpaper, rendered by librsvg (ImageMagick) at the common screen sizes.
Owner: round SKEUOPEAR."""
import json
from ._paint import magick

ORDER = 60
PURPOSE = "wallpaper (approved draft, rendered at 6 sizes)"
SIZES = ((1280, 800), (1440, 900), (1920, 1080), (1920, 1200), (2560, 1600), (3840, 2160))


def render(svg, w, h, out):
    """Cover the w x h screen (crop the longer side), as Plasma's image wallpaper would."""
    magick("-background", "none", "-density", "384", f"svg:{svg}", "-resize", f"{w}x{h}^", "-gravity", "center",
           "-extent", f"{w}x{h}", out=f"png24:{out}")


def build(ctx):
    p = next(x for x in ctx.picks.of_kind("wallpaper"))
    got = ctx.picks.approved(p)
    if got is None:
        raise RuntimeError("wallpaper: not approved (the global theme needs one)")
    rel = f"wallpapers/{ctx.id}"
    img = ctx.build / rel / "contents/images"; img.mkdir(parents=True, exist_ok=True)
    for w, h in SIZES:
        render(got[1], w, h, img / f"{w}x{h}.png")
    render(got[1], 400, 250, ctx.build / rel / "contents/screenshot.png")
    (ctx.build / rel / "metadata.json").write_text(json.dumps({"KPlugin": {
        "Id": ctx.id, "Name": ctx.name, "Authors": ctx.authors, "License": ctx.license}}, indent=1) + "\n")
    ctx.defaults.append(("[Wallpaper]", {"Image": ctx.id}))
    return [rel]
