#!/usr/bin/env python3
"""Guards for parts/kvantum.py (round SKEUOPEAR SE5). Run: QT_QPA_PLATFORM=offscreen python3 tools/theme/test_kvantum.py
Kvantum never fails loudly: an element id missing from the SVG is silently drawn from its built-in default theme
(Enlightenment look) or not at all. So the build output is checked here, against the kvconfig that names the ids:
1. every id of Kvantum's default theme exists in our SVG (else the default look leaks in);
2. every kvconfig section with frame=true has its 8 '<frame.element>-normal-<side>' pieces, with interior=true its
   '<interior.element>-normal', for every state the section can be drawn in;
3. the indicators Kvantum asks for by name exist (combo, header sort, tree disclosure, submenu, tab close, arrows);
4. every frame size written in the kvconfig equals the GEO row the art was sliced with (one source, no stretched pieces);
5. the lnf default names the style key the patched plugin knows ('Skeuopear'), never Breeze or plain kvantum;
6. the skeuopear-controls.patch keys (round SI) are set: buttons and pop-up buttons carry their own disabled label colour
   (normal text at 45 %, #RRGGBBAA), [General] menuitem_theme_height + combo_popup_over_button, and the menu row the
   frame gives around Kvantum's 18-px menu icon box (taller than Inter's 16-px line) is the board's size.menu_row."""
import configparser, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))
from theme.core import Tokens, Picks, Ctx   # noqa: E402
from theme.parts import kvantum             # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        fails.append(name)


SIDES = ("top", "bottom", "left", "right", "topleft", "topright", "bottomleft", "bottomright")
STATES = ("normal", "focused", "pressed", "toggled", "disabled")

with tempfile.TemporaryDirectory() as td:
    ctx = Ctx(root=ROOT, build=Path(td), T=Tokens(ROOT / "design/tokens.json"), picks=Picks(ROOT), id="Skeuopear",
              name="Skeuopear", desc="", version="0", license="", authors=[])
    rels = kvantum.build(ctx)
    d = Path(td) / rels[0]
    svg = (d / "Skeuopear.svg").read_text()
    ids = set(re.findall(r'\bid="([^"]+)"', svg))
    kv = configparser.ConfigParser(interpolation=None, strict=False); kv.optionxform = str
    kv.read(d / "Skeuopear.kvconfig")

    miss = sorted(kvantum.default_ids() - ids)
    check(f"default theme ids covered ({len(ids)} ids)", not miss, ", ".join(miss[:10]))

    missing = []
    for s in kv.sections():
        sec = kv[s]
        if sec.get("frame") == "true":
            el = sec["frame.element"]
            # the focus ring is the one stateless frame: Kvantum asks for '<el>-<side>' (its default theme has focus-top...)
            pre = el if s == "Focus" else f"{el}-normal"
            missing += [f"{s}: {pre}-{side}" for side in SIDES if f"{pre}-{side}" not in ids]
        if sec.get("interior") == "true":
            el = sec["interior.element"]
            if f"{el}-normal" not in ids:
                missing.append(f"{s}: {el}-normal")
    check("every section's frame pieces and interior exist (normal state)", not missing, ", ".join(missing[:10]))

    # a frame drawn in a state without its own pieces falls back to normal: fine, but a state with SOME pieces and not
    # all would mix two looks in one control -> each state is all-or-nothing
    partial = []
    for el in {kv[s]["frame.element"] for s in kv.sections() if kv[s].get("frame") == "true"}:
        for st in STATES:
            have = [side for side in SIDES if f"{el}-{st}-{side}" in ids]
            if have and len(have) != len(SIDES):
                partial.append(f"{el}-{st} ({len(have)}/8)")
    check("no state with only some of its 8 frame pieces", not partial, ", ".join(partial[:10]))

    wanted = ["carrow-down-normal", "harrow-down-normal", "harrow-up-normal", "disc-plus-normal", "disc-minus-normal",
              "menuitem-right-normal", "tab-close-normal", "arrow-down-normal", "arrow-up-normal", "arrow-left-normal",
              "arrow-right-normal", "checkbox-checked-normal", "checkbox-normal", "radio-checked-normal", "radio-normal"]
    gone = [i for i in wanted if i not in ids]
    check("named indicators exist", not gone, ", ".join(gone))

    bad = []
    for s in kv.sections():
        sec = kv[s]
        el = sec.get("frame.element")
        if sec.get("frame") == "true" and el in kvantum.GEO:
            l, t, r, b = kvantum.GEO[el][2:]
            got = tuple(int(sec[f"frame.{k}"]) for k in ("left", "top", "right", "bottom"))
            if got != (l, t, r, b):
                bad.append(f"{s}: {got} vs GEO {(l, t, r, b)}")
    check("kvconfig frame sizes == GEO (slice sizes)", not bad, "; ".join(bad))

    want = ctx.T("color.control.text")[:7] + "%02x" % round(255 * 0.45)   # derive.disabled, Kvantum #RRGGBBAA
    nodis = [s for s in ("PanelButtonCommand", "PanelButtonTool", "DropDownButton", "ComboBox", "ToolbarComboBox")
             if not kv.has_section(s) or kv[s].get("text.disabled.color") != want]
    check(f"buttons/pop-ups: text.disabled.color = control.text @45 % ({want})", not nodis, ", ".join(nodis))
    gen = kv["%General"]
    check("[General] menuitem_theme_height + combo_popup_over_button (with combo_menu)",
          all(gen.get(k) == "true" for k in ("menuitem_theme_height", "combo_popup_over_button", "combo_menu")),
          str({k: gen.get(k) for k in ("menuitem_theme_height", "combo_popup_over_button", "combo_menu")}))
    mi = kv["MenuItem"]
    # Kvantum's menu icon box is 18 px (16 + 2, CT_MenuItem); Inter 10 pt text is 16 px: the taller one decides
    row = max(18 + int(mi["frame.top"]) + int(mi["frame.bottom"]) + int(mi["text.margin.top"]) + int(mi["text.margin.bottom"]),
              int(mi["min_height"]))
    check(f"menu row with an 18-px icon box = size.menu_row ({row} vs {ctx.T('size.menu_row')})", row == ctx.T("size.menu_row"))

    keys = [kv_ for f, kv_ in ctx.defaults if f == "[kdeglobals][KDE]"]
    check("lnf default widgetStyle=Skeuopear", keys and keys[-1].get("widgetStyle") == "Skeuopear", str(keys))

sys.exit(1 if fails else 0)
