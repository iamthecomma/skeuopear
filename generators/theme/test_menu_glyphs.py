"""ART1 (2026-12-18): new menu / launcher glyphs ship nothing until the user's pick (pack ART1) is set; every drawing is
well-formed; the tray's EXTRA names draw their own glyph (not Wi-Fi); all 24 pointers are drawn in code.
    python3 -m pytest generators/theme/test_menu_glyphs.py   (or python3 generators/theme/test_menu_glyphs.py)"""
import sys, tempfile, xml.dom.minidom
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from theme import launcher_glyphs as L, menu_glyphs as M          # noqa: E402
from theme.parts import tray_placeholders as TP, cursors as CU, _battery as BAT   # noqa: E402


def test_picks_shipped():
    # pack ART1 (user 2026-12-18): menus "line", launcher "A"; None still writes nothing
    assert M.APPROVED == "line" and L.APPROVED == "A"
    with tempfile.TemporaryDirectory() as t:
        assert len(M.write(Path(t))) == 2 and len(list(Path(t, "actions/16").glob("*.svg"))) == 20


def test_art2_redraws_on_the_standard():
    # ART2: up / home / trash follow the symbolic set: round caps + joins, no butt-capped or rect pieces
    for n in ("go-up", "go-home", "edit-delete"):
        g = M.glyphs("line")[n]
        assert "<rect" not in g and "butt" not in g, n
        assert g.count('stroke-linecap="round"') == g.count("<path") and 'stroke-linejoin="round"' in g, n
        xml.dom.minidom.parseString(M.svg(n))


def test_drawings_parse():
    assert len(M.NAMES) == 20
    for look in M.LOOKS:
        for n in M.NAMES:
            xml.dom.minidom.parseString(M.svg(n, look))
    for o in "AB":
        s = L.launcher_set(o)
        assert len(s) == len(L.LAUNCHER)
        for v in s.values():
            xml.dom.minidom.parseString(v)


def test_menu_write_when_picked():
    with tempfile.TemporaryDirectory() as t:
        d = M.write(Path(t), "line")
        assert d == ["actions/16", "actions/16@2x"] and len(list(Path(t, "actions/16").glob("*.svg"))) == 20


def test_tray_extra_not_wifi():
    for n, g in TP.EXTRA.items():
        out = TP.glyph(n, "#8e8e8e")
        assert out and (g is None or "A3 3 0 0 0" not in out), n
    assert set(TP.EXTRA) <= set(TP.names()[0])


def test_bar_one_colour_and_states():
    # ART2: every bar glyph in the one colour given; Wi-Fi off slashed, Do Not Disturb a moon, pear on a square canvas
    c = "#e2e2e2"
    assert "M4.5 4.5L17.5 17.5" in TP.glyph("network-wireless-offline", c)
    assert "M4.5 4.5L17.5 17.5" not in TP.glyph("network-wireless-60", c)
    assert "A8.6 8.6" in TP.glyph("notifications-disabled", c)
    assert TP.PEAR_NAME in TP.names()[0] and "#8e8e8e" not in TP.glyph(TP.PEAR_NAME, c)
    cols = {"text": "#ececec", "dim": "#8e8e8e", "fill": "#5a5a5a", "line": c, "ink": "#242424", "low": "#f5a623",
            "critical": "#ff5c50", "low_at": 20, "critical_at": 10}
    g = BAT.status_glyph("battery-070", .7, cols)
    assert "#8e8e8e" not in g and "#5a5a5a" not in g and c in g
    assert "#f5a623" in BAT.status_glyph("battery-020", .2, cols) and "#ff5c50" in BAT.status_glyph("battery-010", .1, cols)
    assert "#242424" in BAT.status_glyph("battery-050-charging", .5, cols)


def test_all_pointers_in_code():
    from theme import cursor_art as A
    assert len(CU.SK2) == 24 and all(v in A.HOT for v in CU.SK2.values())


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
