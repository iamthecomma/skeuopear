"""ART1 (2026-12-18): new menu / launcher glyphs ship nothing until the user's pick (pack ART1) is set; every drawing is
well-formed; the tray's EXTRA names draw their own glyph (not Wi-Fi); all 24 pointers are drawn in code.
    python3 -m pytest generators/theme/test_menu_glyphs.py   (or python3 generators/theme/test_menu_glyphs.py)"""
import sys, tempfile, xml.dom.minidom
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from theme import launcher_glyphs as L, menu_glyphs as M          # noqa: E402
from theme.parts import tray_placeholders as TP, cursors as CU   # noqa: E402


def test_gated_until_picked():
    with tempfile.TemporaryDirectory() as t:
        assert M.APPROVED is None and M.write(Path(t)) == []
        assert L.APPROVED is None and L.write(Path(t)) == []
        assert not any(Path(t).rglob("*"))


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


def test_all_pointers_in_code():
    from theme import cursor_art as A
    assert len(CU.SK2) == 24 and all(v in A.HOT for v in CU.SK2.values())


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
