"""Icon theme: every icon the user approved in Atelier › Theme Drafts (picked drawing or added option), art/icons/, and the
flat top-bar glyphs of our own Mountain Lion drawings (skeuo-library original-icons/<own>/glyph.svg, tracked in git; the
image build reads the copies vendor/refresh.py made in generators/vendor/glyphs/, never the private checkout: R2N).
The rest inherits Breeze (dark), the only fallback (ARCHITECTURE "Icons"; Papirus dropped 2026-12-15, D2).
Owner: round SKEUOPEAR. Moved from tools/build.py (SD) unchanged except: picks come from ctx.picks, which also resolves
options the user added from other drawings, and fails loudly for an approved pick with no file.
Never: reads another theme's INSTALLED files (~/.local/share/icons): until SH (2026-12-02) the OWN: icons were copied from
the installed Mountain Lion theme, so a fresh machine silently built a different theme, and here Mountain Lion's renders
(the gear) hid the approved Skeuopear drawings at every fixed size. Tested by: tools/theme/test_fresh.py."""
import json, shutil, subprocess
from pathlib import Path
from ..core import PickError, sibling

ORDER = 30
PURPOSE = "icons (approved drafts + own top-bar glyphs, over Breeze dark)"
GLYPH_SIZES = (16, 22, 24)      # a glyph.svg covers 16..24 px (top bar, menus), 1x and 2x: as skeuo-library build_icon_theme.py
GLYPH_BETWEEN = (25, 31)        # ...and, as <context>/glyphs, the odd sizes up to 31 px
# icon folder -> index.theme Context. Only the Context values KIconThemes knows (KF6 kicontheme.cpp): a folder whose Context
# is anything else is DROPPED by KIconLoader with only a debug line. Until ST (2026-12-02) scalable folders got
# cdir.capitalize(): "Apps" and "Preferences" hid every approved app and settings icon (Launchpad's Dock tile showed '?').
CONTEXTS = {"actions": "Actions", "apps": "Applications", "categories": "Categories", "devices": "Devices",
            "emblems": "Emblems", "mimetypes": "MimeTypes", "places": "Places", "status": "Status",
            "preferences": "Applications"}    # settings modules: KDE files them among the apps (Papirus did too)
KDE_CONTEXTS = {"Actions", "Animations", "Applications", "Categories", "Devices", "Emblems", "Emotes", "FileSystems",
                "International", "MimeTypes", "Places", "Status", "Legacy"}


VENDORED_GLYPHS = Path(__file__).resolve().parents[2] / "vendor/glyphs"   # generators/vendor/glyphs (refresh.py)


def own_glyphs() -> list[tuple[str, str, Path]]:
    """(context, icon name, glyph.svg) for every OWN: map entry whose drawing has a flat glyph: the vendored copies when
    present (image build, public CI), else the skeuo-library checkout (the old one-machine build)."""
    if (VENDORED_GLYPHS / "map.tsv").is_file():
        out = []
        for ln in (VENDORED_GLYPHS / "map.tsv").read_text().splitlines():
            f = ln.split("\t")
            if ln.startswith("#") or len(f) < 3:
                continue
            g = VENDORED_GLYPHS / f[2] / "glyph.svg"
            if not g.is_file():
                raise FileNotFoundError(f"vendor/glyphs/map.tsv names {f[2]} but {g} is missing (run vendor/refresh.py)")
            out.append((f[0], f[1], g))
        return out
    lib = sibling("skeuo-library")
    out = []
    for ln in (lib / "tools/icon_theme_map.tsv").read_text().splitlines():
        f = ln.split("\t")
        if len(f) >= 3 and not ln.startswith("#") and f[2].startswith("OWN:"):
            g = lib / "original-icons" / f[2][4:] / "glyph.svg"
            if g.is_file():
                out.append((f[0], f[1], g))
    return out


DRAFT_CTX = {"apps": "apps", "places": "places", "devices": "devices", "mimetypes": "mimetypes", "brand": "places", "symbolic": "symbolic",
             # KDE inventory groups (2026-11-24/25): before 2026-11-25 they fell through to "actions"
             "kde-apps": "apps", "kde-places": "places", "kde-mimetypes": "mimetypes", "kde-devices": "devices",
             "kde-settings": "preferences", "kde-categories": "categories", "kde-status": "status", "kde-widgets": "apps"}
LABEL_FIX = {"application-x-compressed-tar": "TGZ", "application-x-bzip-compressed-tar": "TBZ", "application-x-xz-compressed-tar": "TXZ",
             "application-vnd.rar": "RAR", "application-x-rar": "RAR", "application-x-7z-compressed": "7Z", "application-zstd": "ZST",
             "application-x-bzip": "BZ", "application-x-bzip2": "BZ2", "audio-x-vorbis+ogg": "OGG", "audio-x-opus+ogg": "OPUS",
             "audio-mpeg": "MP3", "audio-mp4": "M4A", "image-vnd.microsoft.icon": "ICO", "image-vnd.adobe.photoshop": "PSD",
             "video-x-matroska": "MKV", "video-x-msvideo": "AVI", "video-quicktime": "MOV", "video-3gpp": "3GP", "text-plain": "TXT",
             "application-x-cd-image": "ISO", "application-x-iso9660-image": "ISO", "application-x-apple-diskimage": "DMG",
             "image-svg+xml": "SVG", "image-x-eps": "EPS", "application-postscript": "PS", "text-vcard": "VCF", "text-x-vcard": "VCF",
             "font-ttf": "TTF", "application-x-font-ttf": "TTF", "font-otf": "OTF", "application-x-font-otf": "OTF", "image-jpeg": "JPG",
             # IC2 (2026-11-25): names whose last word is not the extension (the fallback gave EXEC, UNKN, STRE, SHEL, LIST,
             # CALE, COMP, VORB)
             "application-x-executable": "BIN", "unknown": "?", "application-octet-stream": "?",
             "application-x-shellscript": "SH", "text-x-shellscript": "SH", "text-uri-list": "URL", "text-calendar": "ICS",
             "application-x-7z-compressed": "7Z", "audio-x-vorbis+ogg": "OGG"}


def _label(name: str, default: str, kde: bool = False) -> str:
    if name in LABEL_FIX:
        return LABEL_FIX[name]
    if kde:
        from mime_labels import kde_label
        lab = kde_label(name)
        if lab is not None:
            return lab
    tail = name.rsplit("-", 1)[-1].split("+")[0].split(".")[-1]
    return default if tail in ("generic", "") else tail.upper()[:4]


# Keyline pass (pack D5 "decided alone" 3, OK 2026-12-15; ART1 2026-12-18): our own drawings that R1L2's rule-G study found out of
# measure (status/RUN1/R1L2.md l.65) are fitted into the safe area: longest visible side (alpha > 96) = 0.86 of the box,
# visible box centred. part -> (scale, centre x, centre y) measured on the 256 viewBox (QSvgRenderer, ART1). desktop-sharing
# measured 0.85 x 0.51 centred: already in the safe area, nothing to do. The Dock/Launchpad still apply rule G at run time.
KEYLINE = {"system-monitor": (1.085, 136, 122), "set-desktop-multimedia": (0.974, 128, 142),
           "set-desktop-filetype-association": (0.906, 132, 140)}


def keyline(svg: str, part: str) -> str:
    if part not in KEYLINE:
        return svg
    import re
    s, cx, cy = KEYLINE[part]
    m = re.search(r"<svg\b[^>]*>", svg)
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', m.group(0))
    half = int(vb.group(1)) / 2 if vb else 128
    g = f'<g transform="translate({half} {half}) scale({s}) translate({-cx} {-cy})">'
    return svg[:m.end()] + g + svg[m.end():].replace("</svg>", "</g></svg>")


def approved_drafts(ctx, out: Path) -> set[str]:
    """Icons the user approved in Atelier › Theme Drafts (selection/review.json): the picked option (a drawing made for the
    part, or one the user added from elsewhere: ctx.picks), under every name it covers. Document drawings get each type's own
    label. Returns the icon-theme folders used."""
    import re
    man = ctx.picks.manifest
    dirs = set()
    # one meaning, one icon (tools/same_meaning.json): a shared drawing serves the names of every part in its entry
    served, extra_names, design_of = set(), {}, {}
    # this repo: generators/same_meaning.json; the old aluminium-theme layout: tools/. Until R2N the image build looked
    # only in tools/ and silently built every served part on its own (no one-meaning answers)
    sm = next((q for q in (ctx.root / "generators/same_meaning.json", ctx.root / "tools/same_meaning.json") if q.is_file()), None)
    if sm is None:
        raise FileNotFoundError("same_meaning.json (one meaning, one icon) not found under generators/ or tools/")
    same = json.loads(sm.read_text())
    by_part = {q["part"]: q for q in man.get("parts", []) if q["kind"] == "icons"}
    for e in same.get("shared", []):
        server = e["drawing"]["part"]
        for other in e["parts"]:
            if other != server and other in by_part:
                served.add(other)
                extra_names.setdefault(server, []).extend(by_part[other]["names"])
        if e["drawing"].get("design"):
            design_of[server] = e["drawing"]["design"]
    for p in man.get("parts", []):
        if p["kind"] != "icons" or p["part"] in served:
            continue
        got = ctx.picks.approved(p)            # None = not approved; PickError = approved but no file (loud)
        if got is None:
            continue
        v, f = got
        pick = design_of.get(p["part"], v)
        if pick != v:
            ctx.notes.append(f"{p['part']} builds design {pick} (one-meaning answer), the Theme Drafts pick is {v}")
            f = ctx.picks.options(p).get(pick)
            if f is None:
                raise PickError(f"{p['part']}: one-meaning design {pick!r} has no file")
        src = keyline(f.read_text(), p["part"])
        cdir = DRAFT_CTX.get(p["group"], "status" if p["part"].startswith("dialog-") else "actions")
        if p["part"] == "emblems":
            cdir = "emblems"     # Dolphin's file badges live in the emblems context
        sub = f"{cdir}/symbolic" if cdir == "symbolic" else f"{cdir}/scalable"
        if cdir == "symbolic":
            sub = "status/symbolic"
        m = re.search(r">([A-Z0-9]{1,5})</text>", src)
        drawn = re.search(r'data-pear-label="([^"]*)"', src)     # round-3 drawings: the label is drawn as paths
        for n in p["names"] + extra_names.get(p["part"], []):
            svg = src
            if m and p["group"] == "mimetypes":
                svg = src.replace(m.group(0), f">{_label(n, m.group(1))}</text>")
            elif p["part"] == "emblems":
                # one badge style, each name its own mark and colour (the draft file only samples four of them)
                from drafts.objects import emblems
                svg = emblems.for_name(v, n) if n in emblems.MARKS else src
            elif drawn and p["group"] in ("mimetypes", "kde-mimetypes"):
                from drafts.objects import letters
                svg = letters.restamp(src, _label(n, drawn.group(1), kde=p["group"] == "kde-mimetypes"))
            f = out / sub / f"{n}.svg"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(svg)
        dirs.add(sub)
    return dirs


def section(d: str) -> list[str]:
    """index.theme section of icon folder d, derived from its name: <ctx>/<N>[@2x] fixed (as Mountain Lion's builder writes
    it), <ctx>/glyphs, <ctx>/scalable, <ctx>/symbolic."""
    cdir, sub = d.split("/", 1)
    if cdir not in CONTEXTS:
        raise ValueError(f"icon folder {d!r}: no Context for {cdir!r} in CONTEXTS (KIconLoader would drop the folder)")
    context = CONTEXTS[cdir]
    size, _, scale = sub.partition("@")
    if size.isdigit():
        return [f"[{d}]", f"Size={size}", f"Scale={2 if scale == '2x' else 1}", f"Context={context}", "Type=Fixed", ""]
    if sub == "glyphs":
        return [f"[{d}]", f"Size={GLYPH_BETWEEN[0]}", "Scale=1", f"Context={context}", "Type=Scalable",
                f"MinSize={GLYPH_BETWEEN[0]}", f"MaxSize={GLYPH_BETWEEN[1]}", ""]
    if sub in ("scalable", "symbolic"):
        return [f"[{d}]", f"Size={16 if sub == 'symbolic' else 48}", "MinSize=8", "MaxSize=512", "Type=Scalable",
                f"Context={context}", ""]
    raise ValueError(f"icon folder {d!r}: no rule for its index.theme section")


def icons(ctx, out: Path):
    """Approved drafts, art/icons/<context>/<size>/<name>.(svg|png), and the own top-bar glyphs. Folders an earlier part
    wrote into the same theme (tray_placeholders: status/scalable) stay listed in index.theme; an approved drawing of the
    same name and folder replaces the placeholder."""
    dirs = {f.parent.relative_to(out).as_posix() for f in out.glob("*/*/*") if f.suffix in (".svg", ".png")} \
        if out.is_dir() else set()
    for c, name, g in own_glyphs():
        for d in [f"{c}/{s}{x}" for s in GLYPH_SIZES for x in ("", "@2x")] + [f"{c}/glyphs"]:
            (out / d).mkdir(parents=True, exist_ok=True)
            shutil.copy2(g, out / d / f"{name}.svg")
            dirs.add(d)
    art = ctx.root / "art/icons"
    for f in art.rglob("*"):
        if f.is_file() and f.suffix in (".png", ".svg"):
            rel = f.relative_to(art)
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, out / rel)
            dirs.add(rel.parent.as_posix())
    dirs |= approved_drafts(ctx, out)
    from .. import sidebar      # Finder sidebar symbolic names (R2I, review 2 R2-9); style/tools/sidebar_places.py points the places at them
    dirs.add(sidebar.write(out))
    dirs |= set(sidebar.write_small(out, ctx.T("color.text.label")))   # Dolphin's Trash row: fixed names, PNG (R4T, R4Tc)
    from .. import toolbar_glyphs   # pixel-hinted 22 px toolbar glyphs (R3D, Dolphin pins 1 and 3); drawn 1:1 by the style
    dirs |= set(toolbar_glyphs.write(out))
    # ART1 (2026-12-18): Kickoff's leave/tab/search buttons and Dolphin's menu actions, new drawings: each module writes
    # nothing until the user's pick is set in it (pack ART1). Menus after the launcher: at 16 px the pixel-hinted
    # menu "configure" wins over the launcher's 24-grid gear.
    from .. import launcher_glyphs, menu_glyphs
    dirs |= set(launcher_glyphs.write(out, label=ctx.T("color.text.label")))
    dirs |= set(menu_glyphs.write(out))
    used = sorted(dirs)
    lines = ["[Icon Theme]", f"Name={ctx.name}", f"Comment={ctx.desc}", "Inherits=breeze-dark,hicolor", "Example=folder",
             "FollowsColorScheme=true", "Directories=" + ",".join(used), ""]
    for d in used:
        lines += section(d)
    (out / "index.theme").write_text("\n".join(lines))


def build(ctx):
    import sys
    sys.path.insert(0, str(ctx.root / "tools"))      # mime_labels, drafts.objects (as when this lived in tools/build.py)
    rel = f"icons/{ctx.id}"
    icons(ctx, ctx.build / rel)
    ctx.defaults.append(("[kdeglobals][Icons]", {"Theme": ctx.id}))
    return [rel]
