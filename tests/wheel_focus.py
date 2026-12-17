#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R3W proof: the mouse wheel changes a slider / spin box / combo box only after it was clicked; over one that was not
clicked, the view under it scrolls. Offscreen, inside the image, as the fresh test user (tests/run.sh check 9).
Parts (each its own process; a fresh XDG_CONFIG_HOME so nothing of a user's is read):
  widgets  Qt Widgets + Skeuopear QStyle: QScrollArea holding QSlider, QSpinBox, QComboBox
  qqc2     Qt Quick Controls with QT_QUICK_CONTROLS_STYLE=org.kde.skeuopear (Kirigami/KDE apps): ScrollView + Flickable
  plasma   PlasmaComponents3 (panel popups): PC3.ScrollView + Flickable — proves the libplasma overlays are loaded
each with WheelNeedsFocus on (default) and off (skeuopearrc [Input] WheelNeedsFocus=false = stock behaviour).
Per control: wheel 3 notches down while unfocused -> value must stay, the view must scroll; click it -> wheel 3 notches
-> value must change. Off: the unfocused wheel changes the value (stock). Also: focus policies (WheelFocus never left
on), unpolish gives them back. Not checked here: a real compositor's wheel (events enter through QTest.wheelEvent =
QWindowSystemInterface, so Qt's focus and propagation rules run, but not libinput/KWin) — the nested shell check covers that Plasma starts.
  python3 tests/wheel_focus.py [--json OUT]        exit = number of failed checks"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
NOTCH = 120


def child(part, mode):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    cfg = tempfile.mkdtemp(prefix="skeuo-wheel-")
    os.environ["XDG_CONFIG_HOME"] = cfg
    if mode == "off":
        with open(os.path.join(cfg, "skeuopearrc"), "w") as f:
            f.write("[Input]\nWheelNeedsFocus=false\n")
    if part in ("qqc2", "plasma"):
        os.environ["QT_QUICK_CONTROLS_STYLE"] = os.environ.get("SKEUO_WHEEL_TEST_STYLE", "org.kde.skeuopear")
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv[:1])
    res = {"part": part, "mode": mode, "controls": {}, "notes": []}

    if part == "widgets":
        from PySide6.QtWidgets import (QComboBox, QLineEdit, QScrollArea, QSlider, QSpinBox, QStyleFactory, QVBoxLayout,
                                       QWidget)
        wstyle = os.environ.get("SKEUO_WHEEL_TEST_WSTYLE", "Skeuopear")   # harness smoke runs only
        if wstyle not in QStyleFactory.keys():
            res["error"] = f"{wstyle} style plugin not found"; return res
        app.setStyle(wstyle)
        area = QScrollArea(); area.resize(320, 240); area.setWidgetResizable(True)
        page = QWidget(); lay = QVBoxLayout(page)
        field = QLineEdit(); slider = QSlider(Qt.Orientation.Horizontal); slider.setRange(0, 100); slider.setValue(50)
        spin = QSpinBox(); spin.setRange(0, 100); spin.setValue(50)
        combo = QComboBox(); combo.addItems(list("abcdef")); combo.setCurrentIndex(2)
        for w in (field, slider, spin, combo):
            lay.addWidget(w)
        lay.addSpacing(1200); area.setWidget(page); area.show(); area.activateWindow()
        QTest.qWaitForWindowActive(area); field.setFocus(); QTest.qWait(100)
        bar = area.verticalScrollBar()
        res["focusPolicy"] = {n: int(w.focusPolicy().value) for n, w in (("slider", slider), ("spin", spin), ("combo", combo))}
        get = {"slider": slider.value, "spin": spin.value, "combo": combo.currentIndex}
        reset = {"slider": lambda: slider.setValue(50), "spin": lambda: spin.setValue(50), "combo": lambda: combo.setCurrentIndex(2)}

        def wheel(w, n=3):
            for _ in range(n):   # a real (spontaneous) wheel through the window: Qt's focus + propagation rules run
                QTest.wheelEvent(area.windowHandle(), QPointF(w.mapTo(area, QPoint(w.width() // 2, w.height() // 2))),
                                 QPoint(0, -NOTCH))
                QTest.qWait(60)
            QTest.qWait(500)    # the scroll core animates
        for name, w in (("slider", slider), ("spin", spin), ("combo", combo)):
            bar.setValue(0); QTest.qWait(200)
            field.setFocus(); QTest.qWait(50)
            v0, s0 = get[name](), bar.value()
            wheel(w)
            c = {"unfocused": {"value": [v0, get[name]()], "view": [s0, bar.value()], "hasFocus": w.hasFocus()}}
            bar.setValue(0); QTest.qWait(200)          # the controls back in view
            reset[name]()                               # same start value as the unfocused phase (no saturation)
            target = w.findChild(QLineEdit) if name == "spin" else w
            QTest.mouseClick(target, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                             QPoint(target.width() // 2, target.height() // 2))
            QTest.qWait(150)
            if name == "combo":
                combo.hidePopup(); QTest.qWait(150)
            v1 = get[name]()
            wheel(w)
            c["clicked"] = {"value": [v1, get[name]()], "hasFocus": w.hasFocus(), "view": bar.value()}
            res["controls"][name] = c
        app.setStyle("Fusion"); QTest.qWait(50)
        res["focusPolicyAfterUnpolish"] = {n: int(w.focusPolicy().value) for n, w in (("slider", slider), ("spin", spin), ("combo", combo))}
        return res

    from PySide6.QtQuick import QQuickView
    imp = ("import QtQuick\nimport QtQuick.Controls\n" if part == "qqc2"
           else "import QtQuick\nimport org.kde.plasma.components as QQC\n")
    pre = "" if part == "qqc2" else "QQC."
    qml = imp + f"""
Item {{
    width: 320; height: 240
    {pre}ScrollView {{
        anchors.fill: parent
        Flickable {{
            objectName: "flick"
            contentHeight: col.height
            Column {{
                id: col
                width: 280; spacing: 8
                {pre}TextField {{ objectName: "field"; focus: true; width: 200 }}
                {pre}Slider {{ objectName: "slider"; from: 0; to: 100; value: 50; stepSize: 1; width: 200 }}
                {pre}SpinBox {{ objectName: "spin"; from: 0; to: 100; value: 50 }}
                {pre}ComboBox {{ objectName: "combo"; model: ["a", "b", "c", "d", "e", "f"]; currentIndex: 2; width: 200 }}
                Item {{ width: 1; height: 1200 }}
            }}
        }}
    }}
}}
"""
    path = os.path.join(cfg, f"{part}.qml")
    with open(path, "w") as f:
        f.write(qml)
    from PySide6.QtCore import QUrl
    from PySide6.QtQuick import QQuickItem
    view = QQuickView(); view.setSource(QUrl.fromLocalFile(path))
    if view.status() != QQuickView.Status.Ready:
        res["error"] = "QML load failed: " + "; ".join(e.toString() for e in view.errors()); return res
    view.show(); view.requestActivate(); QTest.qWaitForWindowActive(view); QTest.qWait(200)
    root = view.rootObject()
    find = lambda n: root.findChild(QQuickItem, n)
    flick, field = find("flick"), find("field")
    res["qmlStyle"] = os.environ.get("QT_QUICK_CONTROLS_STYLE")
    prop = {"slider": "value", "spin": "value", "combo": "currentIndex"}
    for name in ("slider", "spin", "combo"):
        it = find(name)
        fp = it.property("focusPolicy")
        res.setdefault("focusPolicy", {})[name] = int(getattr(fp, "value", fp))
        res.setdefault("wheelEnabledUnfocused", {})[name] = it.property("wheelEnabled")
        res.setdefault("type", {})[name] = it.metaObject().className()

    def centre(it):
        return it.mapToScene(QPointF(it.property("width") / 2, it.property("height") / 2)).toPoint()

    def wheel(it, n=3):
        for _ in range(n):
            QTest.wheelEvent(view, QPointF(centre(it)), QPoint(0, -NOTCH))
            QTest.qWait(60)
        QTest.qWait(500)
    for name in ("slider", "spin", "combo"):
        it = find(name)
        flick.setProperty("contentY", 0); QTest.qWait(200)
        field.forceActiveFocus()
        QTest.qWait(50)
        v0, s0 = it.property(prop[name]), flick.property("contentY")
        wheel(it)
        c = {"unfocused": {"value": [v0, it.property(prop[name])], "view": [s0, flick.property("contentY")],
                           "activeFocus": it.property("activeFocus")}}
        flick.setProperty("contentY", 0); QTest.qWait(200)
        it.setProperty(prop[name], 2 if name == "combo" else 50)   # same start value (no saturation)
        QTest.mouseClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, centre(it)); QTest.qWait(200)
        if name == "combo":
            QTest.keyClick(view, Qt.Key.Key_Escape); QTest.qWait(200)   # the click opened its popup
        v1 = it.property(prop[name])
        wheel(it)
        c["clicked"] = {"value": [v1, it.property(prop[name])], "activeFocus": it.property("activeFocus")}
        res["controls"][name] = c
    return res


def judge(r):
    """checks for one part/mode result -> list of (ok, text)"""
    out = []
    tag = f"{r['part']}/{r['mode']}"
    if "error" in r:
        return [(False, f"{tag}: {r['error']}")]
    for name, c in r["controls"].items():
        u, k = c["unfocused"], c["clicked"]
        if r["mode"] == "on":
            out.append((u["value"][0] == u["value"][1], f"{tag} {name}: unfocused wheel leaves value {u['value']}"))
            out.append((u["view"][1] > u["view"][0], f"{tag} {name}: unfocused wheel scrolls the view {u['view']}"))
        else:
            out.append((u["value"][0] != u["value"][1], f"{tag} {name}: setting off = stock, unfocused wheel changes {u['value']}"))
        out.append((k["value"][0] != k["value"][1], f"{tag} {name}: after a click the wheel changes it {k['value']}"))
    if r["mode"] == "on":
        WHEEL = 0xF   # Qt::WheelFocus
        for name, fp in r.get("focusPolicy", {}).items():
            out.append((isinstance(fp, int) and (fp & WHEEL) != WHEEL, f"{tag} {name}: focus policy {fp} is not WheelFocus"))
        if r["part"] == "widgets":
            back = r.get("focusPolicyAfterUnpolish", {})
            out.append((back.get("spin") == 0xF and back.get("combo") == 0xF,
                        f"widgets: unpolish gives spin/combo WheelFocus back {back}"))
    return out


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--child":
        print("RESULT " + json.dumps(child(sys.argv[2], sys.argv[3]), default=str)); return 0
    results, fails = [], 0
    for part in ("widgets", "qqc2", "plasma"):
        for mode in ("on", "off"):
            p = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", part, mode],
                               capture_output=True, text=True, timeout=120)
            line = next((l for l in p.stdout.splitlines() if l.startswith("RESULT ")), None)
            r = json.loads(line[7:]) if line else {"part": part, "mode": mode,
                                                   "error": f"no result (exit {p.returncode}): {p.stderr[-600:]}"}
            results.append(r)
            for ok, text in judge(r):
                fails += not ok
                print(("ok   " if ok else "FAIL ") + text)
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as f:
            json.dump(results, f, indent=1, default=str)
    print(f"failed: {fails}")
    return fails


if __name__ == "__main__":
    sys.exit(main())
