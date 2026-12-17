"""Original glyphs on a 24 px grid: the shared vocabulary of every draft icon (symbolic icons, emblems on folders,
glyphs on app tiles and documents). Drawn here from scratch; no outline comes from any other icon set.

Each glyph is a list of ops:
    "p:<d>"            stroked path              "f:<d>"            filled path
    "c:cx,cy,r"        stroked circle            "C:cx,cy,r"        filled circle
    "r:x,y,w,h,rx"     stroked rounded rect      "R:x,y,w,h,rx"     filled rounded rect
    "g:cx,cy,ro,ri,n"  filled gear with n teeth and a hole
    "@name"            include another glyph
"""
from __future__ import annotations
import math

G: dict[str, list[str]] = {
    # ---- sound
    "speaker": ["f:M3 9h4l5-4v14l-5-4H3z"],
    "wave1": ["p:M15 9.5a3.5 3.5 0 0 1 0 5"],
    "wave2": ["p:M17.5 7a7 7 0 0 1 0 10"],
    "wave3": ["p:M20 4.5a10.5 10.5 0 0 1 0 15"],
    "vol-high": ["@speaker", "@wave1", "@wave2", "@wave3"],
    "vol-medium": ["@speaker", "@wave1", "@wave2"],
    "vol-low": ["@speaker", "@wave1"],
    "vol-off": ["@speaker"],
    "vol-muted": ["@speaker", "p:M16 9.5l5 5M21 9.5l-5 5"],
    "vol-over": ["@vol-high", "p:M19.5 1.5v4M17.5 3.5h4"],
    "vol-danger": ["@speaker", "p:M18 6v7", "C:18,17,1.2"],
    "vol-blocked": ["@speaker", "c:18.5,12,3.5", "p:M16 9.5l5 5"],
    "mic": ["R:9,3,6,11,3", "p:M6 11a6 6 0 0 0 12 0", "p:M12 17v4M9 21h6"],
    "mic-muted": ["@mic", "p:M4 3l16 18"],
    "mic-low": ["@mic", "C:20,19,1"],
    "mic-medium": ["@mic", "C:20,19,1", "C:20,15.5,1"],
    "mic-high": ["@mic", "C:20,19,1", "C:20,15.5,1", "C:20,12,1"],
    "headphones": ["p:M4 15v-3a8 8 0 0 1 16 0v3", "R:3,14,4.5,7,1.5", "R:16.5,14,4.5,7,1.5"],
    "headset": ["@headphones", "p:M19 20.5q-2.5 2-6.5 1.5"],
    "speakers": ["r:3,3,8,18,2", "r:13,3,8,18,2", "c:7,15,2", "c:17,15,2", "C:7,7.5,1", "C:17,7.5,1"],
    "audio-card": ["r:3,6,18,11,1.5", "R:6,9,5,5,1", "p:M14 9.5h4M14 13h4M6 17v2M9 17v2M12 17v2M15 17v2"],
    "note": ["f:M10 17.5a2.6 2.6 0 1 1-1.6-2.4V5.2l10-2.2v12.5a2.6 2.6 0 1 1-1.6-2.4V7.4L10 8.8z"],
    "rec": ["c:12,12,9", "C:12,12,5"],
    "pause": ["R:7,5,3.5,14,1", "R:13.5,5,3.5,14,1"],
    # ---- devices
    "monitor": ["r:3,4,18,12,1.5", "p:M9 20h6M12 16v4"],
    "laptop": ["r:5,5,14,10,1.2", "f:M2 17h20l-1.5 2.5h-17z"],
    "tablet": ["r:6,2,12,20,2.2", "C:12,19,0.9"],
    "hdd": ["r:3,7,18,10,2", "C:17,12,1.2", "p:M6 12h6"],
    "ssd": ["r:3,7,18,10,2", "R:6,9.5,3,5,0.6", "R:10.5,9.5,3,5,0.6", "C:17.5,12,1"],
    "usb": ["p:M12 3v14", "C:12,19,2", "p:M12 12l-4-2V7.5M12 14l4-2V9", "C:8,6.5,1.3", "R:15,7,2.2,2.2,0.3"],
    "disc": ["c:12,12,9", "c:12,12,2.5", "p:M12 6a6 6 0 0 1 6 6"],
    "pendrive": ["r:8,9,8,12,1.8", "r:9.5,3.5,5,5.5,0.5", "p:M11 5.5h2"],
    "sdcard": ["p:M7 3h7.5L18 6.5V21H7z", "p:M10 3v3.5M12.5 3v3.5"],
    "eject": ["f:M12 5l7 8H5z", "R:5,16,14,2.6,0.6"],
    "server": ["r:4,3,16,8,1.5", "r:4,13,16,8,1.5", "C:7.5,7,1", "C:7.5,17,1", "p:M12 7h5M12 17h5"],
    "people": ["c:8.5,8,3.2", "p:M2.5 20a6 6 0 0 1 12 0", "c:17,9,2.6", "p:M15.5 14.4a5 5 0 0 1 6.5 4.8"],
    "person": ["c:12,8,4", "p:M4 21a8 8 0 0 1 16 0"],
    "displays-two": ["r:2,5,11,8,1", "r:11,10,11,8,1", "p:M5 16h3"],
    "displays-joined": ["r:2,6,10,8,1", "r:12,6,10,8,1", "p:M7 18h10M12 14v4"],
    "printer": ["p:M7 9V3h10v6", "r:3,9,18,8,2", "r:7,14,10,7,0.6", "C:17.5,12,0.9"],
    "mouse": ["r:7,3,10,18,5", "p:M12 3v6"],
    "touchpad": ["r:3,4,18,15,2", "p:M3 14.5h18M12 14.5V19"],
    "keyboard": ["r:2,6,20,12,2", "C:6,10,0.9", "C:9.3,10,0.9", "C:12.6,10,0.9", "C:15.9,10,0.9", "C:18.2,10,0.9", "p:M7 14.5h10"],
    "keys": ["r:3,3,18,18,4", "p:M9 9h6v6H9z", "c:7.5,7.5,1.6", "c:16.5,7.5,1.6", "c:7.5,16.5,1.6", "c:16.5,16.5,1.6"],
    "chip": ["r:6,6,12,12,1.5", "R:9.5,9.5,5,5,0.8", "p:M9 3v3M12 3v3M15 3v3M9 18v3M12 18v3M15 18v3M3 9h3M3 12h3M3 15h3M18 9h3M18 12h3M18 15h3"],
    "scanner": ["r:3,12,18,7,1.5", "p:M3 9.5l17.5-4.5", "p:M6 15.5h8", "C:17.5,15.5,0.9"],
    "camera": ["p:M3 8.5A1.5 1.5 0 0 1 4.5 7H7l1.5-2.5h7L17 7h2.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z", "c:12,13,3.6"],
    "screenshot": ["p:M3 8V3h5M16 3h5v5M21 16v5h-5M8 21H3v-5", "c:12,12,3.2"],
    "bluetooth": ["p:M7 7.5l10 9-5 4.5V3l5 4.5-10 9"],
    "wifi": ["p:M2.5 9a14 14 0 0 1 19 0M5.5 12.5a9.5 9.5 0 0 1 13 0M8.5 16a5 5 0 0 1 7 0", "C:12,19.2,1.4"],
    "ethernet": ["r:5,4,14,12,1.5", "p:M8 16v4h8v-4M9.5 8v3M12 8v3M14.5 8v3"],
    "battery": ["r:2,7,17,10,2", "R:19.5,10,2.5,4,0.8", "R:4.5,9.5,9,5,0.8"],
    "power": ["p:M12 3v9", "p:M7 6.2a8 8 0 1 0 10 0"],
    # R3G: the top-bar battery B's charging bolt and mains plug (user R3-2, 2026-12-17); theme/parts/_battery.py
    # draws them at half size beside the wide battery and on the battery-*-charging status icons
    "bolt": ["f:M13 1.6L5.8 13.2h5.4L9.6 22.4L18.2 10.4H12.6L14.4 1.6z"],
    "plug": ["R:7.4,1.6,2.4,6,1", "R:14.2,1.6,2.4,6,1", "f:M5 7.6h14v5.2a7 7 0 0 1-5.2 6.8V22.4h-3.6V19.6A7 7 0 0 1 5 12.8z"],
    # ---- places
    "folder": ["p:M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h8.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z"],
    "folder-open": ["p:M3 17V6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h7.5A1.5 1.5 0 0 1 20 8.5V10", "p:M3 19l3-8.5h16L19 19z"],
    "house": ["p:M3 11.5l9-7.5 9 7.5", "p:M5.5 9.8V20h4.5v-5.5h4V20h4.5V9.8"],
    "download": ["p:M12 3v11M7.5 9.5L12 14l4.5-4.5", "p:M4 15.5V20h16v-4.5"],
    "share": ["C:6,12,2.6", "C:18,5.5,2.6", "C:18,18.5,2.6", "p:M8.3 10.8l7.4-4M8.3 13.2l7.4 4"],
    "globe": ["c:12,12,9", "p:M3 12h18", "p:M12 3c3.2 3 3.2 15 0 18c-3.2-3-3.2-15 0-18"],
    "cloud": ["p:M7 18.5h10a4 4 0 0 0 .6-8A6 6 0 0 0 6.2 10 4.3 4.3 0 0 0 7 18.5z"],
    "magnifier": ["c:10.5,10.5,6.2", "p:M15.2 15.2l5.8 5.8"],
    "lock": ["r:5,11,14,10,2", "p:M8 11V8a4 4 0 0 1 8 0v3", "C:12,16,1.4"],
    "flame": ["p:M12 2.8c1.2 4 6.2 6 6.2 11.2a6.2 6.2 0 0 1-12.4 0c0-3 1.8-4.3 2.2-7 2 1.2 2.8 3.2 2.8 5.1 1.3-2.2 1.6-6 1.2-9.3z"],
    "grid": ["R:4,4,6.5,6.5,1.6", "R:13.5,4,6.5,6.5,1.6", "R:4,13.5,6.5,6.5,1.6", "R:13.5,13.5,6.5,6.5,1.6"],
    "code": ["p:M8 7l-5 5 5 5M16 7l5 5-5 5M14 4.5l-4 15"],
    "ruler": ["r:3,8,18,8,1.2", "p:M6.5 8v3M10 8v4.5M13.5 8v3M17 8v4.5"],
    "trash": ["p:M4 6.5h16", "p:M9.5 6.5V4h5v2.5", "p:M6 6.5l1.1 14.5h9.8L18 6.5", "p:M10 10.5v7M14 10.5v7"],
    "trash-full": ["@trash", "f:M7 5.4c.3-2.4 3-3.2 4.6-1.7 1.5-1.9 4.6-1.2 5.2 1.4z"],
    "eye": ["p:M2 12s3.8-7 10-7 10 7 10 7-3.8 7-10 7S2 12 2 12z", "C:12,12,3"],
    "plus": ["p:M12 5v14M5 12h14"],
    "star": ["p:M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"],
    "pear": ["p:M12 6.2c-2.4 0-3.4 1.9-3.4 3.9 0 1.5-.9 2.5-1.9 3.8A5.5 5.5 0 0 0 12 21a5.5 5.5 0 0 0 5.3-7.1c-1-1.3-1.9-2.3-1.9-3.8 0-2-1-3.9-3.4-3.9z",
             "p:M12 6.2V3.4", "f:M12.4 4.6c.9-1.6 3-2.2 4.6-1.6-.6 1.6-2.7 2.6-4.6 1.6z"],
    "pear-split": ["@pear", "p:M12 9v12"],
    # ---- documents / text
    "page": ["p:M6 3h8l5 5v13H6z", "p:M14 3v5h5"],
    "lines": ["p:M5 6h14M5 10h14M5 14h14M5 18h9"],
    "page-lines": ["@page", "p:M9 12h7M9 15h7M9 18h4.5"],
    "pencil": ["p:M4 20l1.1-4.6L16 4.5l3.5 3.5L8.6 18.9z", "p:M14 6.5l3.5 3.5"],
    "aa": ["p:M3 19l5-14 5 14M5 14h6", "c:17.5,15.6,3.1", "p:M20.6 12.2V19"],
    "picture": ["r:3,5,18,14,2", "C:8,9.6,1.7", "p:M3 17l5-5 4 4 3-3 6 6"],
    "film": ["r:3,5,18,14,1.5", "p:M7 5v14M17 5v14M3 9h4M3 15h4M17 9h4M17 15h4"],
    "archive": ["r:3,4,18,5,1", "p:M5 9v11h14V9", "p:M10 13h4"],
    "zipper": ["p:M12 3v11", "p:M10 4h2M12 6h2M10 8h2M12 10h2", "r:10,14,4,5,1.5"],
    "calendar": ["r:3,5,18,16,2", "p:M3 10h18M8 3v4M16 3v4", "C:8,14.5,1", "C:12,14.5,1", "C:16,14.5,1"],
    "card": ["r:2,5,20,14,2", "c:8,11,2.4", "p:M4.5 17a3.5 3.5 0 0 1 7 0M14 10h5M14 13.5h5"],
    "link": ["p:M10 14a4 4 0 0 0 5.7 0l3.3-3.3a4 4 0 0 0-5.7-5.7l-1.4 1.4", "p:M14 10a4 4 0 0 0-5.7 0L5 13.3a4 4 0 0 0 5.7 5.7l1.4-1.4"],
    "terminal": ["r:2,4,20,16,2", "p:M6 9l3 3-3 3M11 15h6"],
    "pulse": ["p:M2 13h4l2.2-6 4 12 3-9 2 3H22"],
    "calculator": ["r:5,2,14,20,2.2", "R:7.5,4.5,9,4,0.8", "C:9,12,1", "C:12,12,1", "C:15,12,1", "C:9,15.5,1", "C:12,15.5,1", "C:15,15.5,1", "C:9,19,1", "C:12,19,1", "C:15,19,1"],
    "diamond": ["p:M12 2.5l9.5 9.5-9.5 9.5L2.5 12z"],
    "wallet": ["r:3,6,18,13,2", "p:M3 9.5h14", "r:14,11.5,7,5,1.5", "C:16.8,14,0.9"],
    "lifebuoy": ["c:12,12,9", "c:12,12,3.8", "p:M5.6 5.6l3.7 3.7M14.7 14.7l3.7 3.7M18.4 5.6l-3.7 3.7M9.3 14.7l-3.7 3.7"],
    "question": ["c:12,12,9", "p:M9.5 9.6a2.5 2.5 0 1 1 3.6 2.3c-.7.4-1.1 1-1.1 1.8v.4", "C:12,17.2,1.1"],
    "info": ["c:12,12,9", "p:M12 11v6", "C:12,7.6,1.2"],
    "error": ["c:12,12,9", "p:M8.6 8.6l6.8 6.8M15.4 8.6l-6.8 6.8"],
    "warning": ["p:M12 3.2l9.6 17.3H2.4z", "p:M12 9.8v5", "C:12,17.6,1.1"],
    "pie": ["c:12,12,9", "f:M12 12V3a9 9 0 0 1 9 9z", "p:M12 12l-6.4 6.4"],
    "log": ["@page", "p:M9 11h2M9 14h2M9 17h2M12.5 11h3.5M12.5 14h3.5M12.5 17h3.5"],
    # ---- image tools
    "crop": ["p:M6 2.5V18h15.5M2.5 6H18v15.5"],
    "denoise": ["C:6,6,1.2", "C:12,6,1.2", "C:18,6,1.2", "C:9,12,1.2", "C:15,12,1.2", "C:6,18,1.2", "C:12,18,1.2", "C:18,18,1.2"],
    "filter": ["c:9,9.5,5", "c:15,9.5,5", "c:12,14.8,5"],
    "hourglass": ["p:M6 3h12M6 21h12", "p:M7.5 3c0 5.5 9 5.5 9 9s-9 3.5-9 9M16.5 3c0 5.5-9 5.5-9 9s9 3.5 9 9"],
    "redeye": ["@eye", "C:12,12,1.3"],
    "resize": ["p:M14 4h6v6M10 20H4v-6M20 4l-6.5 6.5M4 20l6.5-6.5"],
    "sharpen": ["p:M12 3.5l9 16.5H3z", "f:M12 3.5V20H3z"],
    "straighten": ["p:M3 17l18-7", "p:M3 20.5h18", "c:12,13.5,1.6"],
    # ---- system / preferences
    "gear": ["g:12,12,9.2,3.2,8"],
    "accessibility": ["c:12,12,9.5", "C:12,7,1.6", "p:M7 9.6l5 1.1 5-1.1M12 10.7v3.1l-2.9 4.4M12 13.8l2.9 4.4"],
    "bell": ["p:M6 16.5V11a6 6 0 0 1 12 0v5.5l2 2H4z", "p:M10 21h4"],
    "shield": ["p:M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"],
    "shield-child": ["@shield", "c:12,10,1.8", "p:M9 16a3 3 0 0 1 6 0"],
    "shield-key": ["@shield", "c:12,10.5,2.2", "p:M12 12.7v4.3"],
    "clock": ["c:12,12,9", "p:M12 7v5l3.5 2.2"],
    # R2I (review 2, R2-9): Finder sidebar "Recent Locations" (a place pin with clock hands); approved in review 4 (R4-1, 2026-12-17)
    "pin-clock": ["p:M12 21.5c-3.6-4-6.5-7.6-6.5-11.5a6.5 6.5 0 0 1 13 0c0 3.9-2.9 7.5-6.5 11.5z", "p:M12 6.6v3.6l2.4 1.5"],
    "flag": ["p:M5 21V3.5", "p:M5 4h12l-2.5 4 2.5 4H5"],
    "palette": ["p:M12 3a9 9 0 1 0 0 18c1.5 0 2-1 1.5-2s0-2 1.5-2H18a3 3 0 0 0 3-3c0-6-4-11-9-11z", "C:7.5,11,1.3", "C:10,7,1.3", "C:14.5,7,1.3", "C:17,10.5,1.3"],
    "details": ["p:M9 7h11M9 12h11M9 17h11", "C:5,7,1.3", "C:5,12,1.3", "C:5,17,1.3"],
    "proxy": ["@globe", "p:M15 18h7M19.5 15.5L22 18l-2.5 2.5"],
    "sliders": ["p:M5 3v18M12 3v18M19 3v18", "R:3,13,4,3,1", "R:10,6,4,3,1", "R:17,15,4,3,1"],
    "brush": ["p:M14.5 4.5l5 5-7 7-5-5z", "p:M7.5 11.5L4 15c-1 1-1 3.5-1 5 1.5 0 4 0 5-1l3.5-3.5"],
    "rocket": ["p:M12 2.5c3.5 2.5 5 6.5 4.2 11.5H7.8C7 9 8.5 5 12 2.5z", "c:12,9,1.8", "p:M7.8 14L5 17h4M16.2 14l2.8 3h-4M10 18v3M14 18v3"],
    "remote": ["@displays-two", "p:M15 3.5h4.5V8M19.5 3.5l-4 4"],
}


def gear_path(cx, cy, ro, ri, n):
    """A gear outline (teeth on a circle) with a round hole: one path, even-odd fill."""
    pts = []
    root = ro * 0.78
    for i in range(n):
        a0 = 2 * math.pi * i / n
        for da, r in ((-0.30, root), (-0.17, ro), (0.17, ro), (0.30, root)):
            a = a0 + da * 2 * math.pi / n
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"
    d += f" M{cx + ri:.2f} {cy:.2f} a{ri} {ri} 0 1 0 {-2 * ri:.2f} 0 a{ri} {ri} 0 1 0 {2 * ri:.2f} 0Z"
    return d


def ops(name: str) -> list[str]:
    out = []
    for o in G[name]:
        if o.startswith("@"):
            out += ops(o[1:])
        else:
            out.append(o)
    return out


def render(name: str, *, stroke="currentColor", fill=None, width=1.8, cls="", x=0.0, y=0.0, scale=1.0, opacity=1.0,
           fill_opacity=None, extra="") -> str:
    """SVG elements for a glyph at (x, y) in its 24-grid times scale. fill defaults to the stroke colour.
    fill_opacity < 1 = duotone (filled parts lighter)."""
    fill = fill or stroke
    fo = f' fill-opacity="{fill_opacity}"' if fill_opacity is not None else ""
    c = f' class="{cls}"' if cls else ""
    st = f'fill="none" stroke="{stroke}" stroke-width="{width / scale:.3f}" stroke-linecap="round" stroke-linejoin="round"{c}'
    fl = f'fill="{fill}"{fo}{c}'
    el = []
    for o in ops(name):
        k, v = o[0], o[2:]
        if k == "p":
            el.append(f'<path d="{v}" {st}/>')
        elif k == "f":
            el.append(f'<path d="{v}" {fl}/>')
        elif k in "cC":
            cx, cy, r = v.split(",")
            el.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" {st if k == "c" else fl}/>')
        elif k in "rR":
            rx_, ry_, w, h, rr = v.split(",")
            el.append(f'<rect x="{rx_}" y="{ry_}" width="{w}" height="{h}" rx="{rr}" {st if k == "r" else fl}/>')
        elif k == "g":
            cx, cy, ro, ri, n = (float(a) for a in v.split(","))
            el.append(f'<path d="{gear_path(cx, cy, ro, ri, int(n))}" fill-rule="evenodd" {fl}/>')
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.4f})"{op}{extra}>' + "".join(el) + "</g>"
