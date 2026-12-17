"""Top-bar battery plasmoid org.skeuopear.battery (R3G, user pack R3-2 2026-12-17: option B, number inside the battery).
Copies the QML package from plasma/plasmoids/org.skeuopear.battery/ and GENERATES what it draws with from the icon
pack's battery drawing (_battery.py): contents/ui/geometry.js (sizes, layout per state, colours from design/tokens.json)
and contents/images/bolt.svg, plug.svg (glyphs.py "bolt"/"plug"). Installed to /usr/share/plasma/plasmoids/<Id>; the
look-and-feel layout (parts/lnf.py) puts it left of the tray and hides the stock battery in the tray (its popup is what
a click opens). Owner: round SKEUOPEAR.
Never: numbers or colours typed into the QML (they would drift from the status icons the same code draws)."""
import json, shutil
from pathlib import Path
from . import _battery

ORDER = 26
PURPOSE = "top-bar battery plasmoid (B: number inside the battery), drawn from the icon pack's battery code"
ID = "org.skeuopear.battery"
SRC = Path(__file__).resolve().parents[3] / "plasma/plasmoids" / ID


def build(ctx):
    rel = f"plasma/plasmoids/{ID}"
    dst = ctx.build / rel
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(SRC, dst)
    c = _battery.colours(ctx.T)
    (dst / "contents/ui/geometry.js").write_text(_battery.geometry_js(c))
    (dst / "contents/images").mkdir(parents=True, exist_ok=True)
    (dst / "contents/images/bolt.svg").write_text(_battery.side_svg("bolt", c["text"]))
    (dst / "contents/images/plug.svg").write_text(_battery.side_svg("plug", c["dim"]))
    meta = json.loads((dst / "metadata.json").read_text())
    ctx.notes.append(f"battery bar: plasmoid {meta['KPlugin']['Id']} (geometry.js + bolt/plug from _battery.py)")
    return [rel]
