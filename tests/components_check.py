#!/usr/bin/env python3
"""Components check: the C++ parts the image builds are installed and load on the image's own Qt.
Purpose: the R1D trap (a plugin built on a newer Qt is refused) and missing libraries show up here, not on a Mac.
  Run as the fresh test user inside the image (offscreen): the Skeuopear QStyle loads (QStyleFactory), the Qt Quick
  style + scroll module import with QT_QUICK_CONTROLS_STYLE=org.kde.skeuopear, every shell program and plugin is
  present with all libraries resolved (ldd), the environment.d line and GTK 4 asset units are installed.
  The frame (KDecoration) plugin's loading is proven by the nested KWin check (decoration = org.kde.skeuopear).
"""
import glob, json, os, subprocess, sys
from pathlib import Path

os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_CONTROLS_STYLE="org.kde.skeuopear")
bad, info = [], {}
info["built_against"] = Path("/usr/share/skeuopear/built-against.txt").read_text().split("\n") \
    if Path("/usr/share/skeuopear/built-against.txt").exists() else "missing"
need = {
    "frame plugin": "/usr/lib64/qt6/plugins/org.kde.kdecoration3/org.kde.skeuopear.so",
    "style plugin": "/usr/lib64/qt6/plugins/styles/skeuopear.so",
    "qtquick scroll": "/usr/lib64/qt6/qml/org/kde/skeuopear/scroll/libskeuopearquickscroll.so",
    "qtquick style": "/usr/lib64/qt6/qml/org/kde/skeuopear/ScrollView.qml",
    "dock": "/usr/bin/macdock", "spotlight": "/usr/bin/skeuopear-search", "desktop": "/usr/bin/skeuopear-desktop",
    "delete-helper": "/usr/bin/skeuopear-delete", "keyremap": "/usr/bin/skeuopear-keys",
    "frame recipe": "/usr/share/skeuopear/frame/recipes/skeuopear.json",
    "environment.d": "/usr/lib/environment.d/60-skeuopear.conf",
    "clock plugin": "/usr/lib64/qt6/qml/org/skeuopear/clock/private/libskeuopearclockplugin.so",
    "clock applet": "/usr/share/plasma/plasmoids/org.skeuopear.clock/metadata.json",
    "pre-shell layout tool": "/usr/libexec/skeuopear/pre-shell-layout",
    "pre-shell layout drop-in": "/usr/lib/systemd/user/plasma-plasmashell.service.d/40-skeuopear-pre-shell-layout.conf",
    "gtk4 assets unit": "/usr/lib/systemd/user/default.target.wants/skeuopear-gtk4-assets.path",
    "reduce motion sync": "/usr/libexec/skeuopear/motion-sync",
    "experiments sync": "/usr/libexec/skeuopear/experiments-sync",
    "settings migrate": "/usr/libexec/skeuopear/settings-migrate",
    "mac features": "/usr/bin/skeuopear-features",
    "reduce motion unit": "/usr/lib/systemd/user/default.target.wants/skeuopear-motion.path",
    # Keep in Dock everywhere (KEEP1): Dolphin/KIO plugin, Kickoff's bridge applet, its words + plasmashell language
    "keep-in-dock file plugin": "/usr/lib64/qt6/plugins/kf6/kfileitemaction/macdockfileitemaction.so",
    "keep-in-dock kickoff bridge": "/usr/share/plasma/plasmoids/org.kde.plasma.expandingiconstaskmanager/metadata.json",
    "keep-in-dock words": "/usr/share/locale/en_US@skeuopear/LC_MESSAGES/libkicker.mo",
    "keep-in-dock language drop-in": "/usr/lib/systemd/user/plasma-plasmashell.service.d/skeuopear-kicker-words.conf",
}
for what, path in need.items():
    hits = glob.glob(path)
    if not hits:
        bad.append(f"{what}: {path} missing"); continue
    if path.endswith(".so") or path.startswith("/usr/bin/"):
        nf = [l.strip() for l in subprocess.run(["ldd", hits[0]], capture_output=True, text=True).stdout.splitlines()
              if "not found" in l]
        if nf:
            bad.append(f"{what}: unresolved libraries {nf}")
from PySide6 import QtCore, QtWidgets, QtQml, QtQuickControls2   # noqa: E402
info["runtime_qt"] = QtCore.qVersion()
# PySide6 comes from the image (image/runtime-deps.txt); if the test layer (tests/Containerfile) pulled a newer Qt, this
# check would load our plugins on a Qt the image does not ship and prove nothing about the image
built_qt = next((l.split()[1].split("-")[0] for l in info["built_against"] if l.startswith("qt6-qtbase ")), None) \
    if isinstance(info["built_against"], list) else None
if built_qt != info["runtime_qt"]:
    bad.append(f"runtime Qt {info['runtime_qt']} != Qt the image was built against ({built_qt}): test layer changed Qt?")
app = QtWidgets.QApplication(sys.argv)
keys = QtWidgets.QStyleFactory.keys()
info["styles"] = keys
if "Skeuopear" not in keys:
    bad.append(f"QStyle 'Skeuopear' not loadable (keys {keys})")
elif QtWidgets.QStyleFactory.create("Skeuopear") is None:
    bad.append("QStyleFactory.create('Skeuopear') returned None")
eng = QtQml.QQmlEngine()
for name, src in {"scroll module": b"import QtQuick\nimport org.kde.skeuopear.scroll as Sk\nItem {}\n",
                  "ScrollView via style": b"import QtQuick\nimport QtQuick.Controls\nScrollView {}\n",
                  "clock agenda client": b"import QtQuick\nimport org.skeuopear.clock.private as C\nC.AgendaClient {}\n"}.items():
    c = QtQml.QQmlComponent(eng)
    c.setData(src, QtCore.QUrl("file:///check.qml"))
    o = c.create()
    if o is None:
        bad.append(f"QML {name}: {[e.toString() for e in c.errors()]}")
    elif name == "ScrollView via style":
        info["scrollview_type"] = o.metaObject().className()
# Keep in Dock words (KEEP1): the plasmashell wrapper puts en_US@skeuopear first ONLY for English/unset sessions; any
# other language keeps its own (a pt_BR session must stay Portuguese). Runs the drop-in's own command with a fake shell.
dropin = Path("/usr/lib/systemd/user/plasma-plasmashell.service.d/skeuopear-kicker-words.conf")
if dropin.exists():
    cmd = next((l.split("=", 1)[1] for l in dropin.read_text().splitlines() if l.startswith("ExecStart=/")), "")
    script = cmd.split("'", 1)[1].rsplit("'", 1)[0].replace("$$", "$").replace(
        "exec /usr/bin/plasmashell --no-respawn", 'printf %s "$LANGUAGE"') if "'" in cmd else ""
    want = {"LANG=en_US.UTF-8": "en_US@skeuopear:en_US", "LANG=C.UTF-8": "en_US@skeuopear:en_US",
            "LANG=pt_BR.UTF-8": "", "LANG=pt_BR.UTF-8 LANGUAGE=pt_BR:en": "pt_BR:en",
            "LANG=en_US.UTF-8 LANGUAGE=en_US:pt_BR": "en_US@skeuopear:en_US:en_US:pt_BR", "LANG=de_DE.UTF-8": ""}
    for env, out in want.items():
        e = {k: v for k, v in os.environ.items() if k not in ("LANG", "LANGUAGE", "LC_ALL", "LC_MESSAGES")}
        e.update(dict(x.split("=", 1) for x in env.split()))
        got = subprocess.run(["/bin/sh", "-c", script], env=e, capture_output=True, text=True).stdout if script else None
        if got != out:
            bad.append(f"keep-in-dock language wrapper: {env} -> LANGUAGE={got!r}, want {out!r}")
info["quick_style"] = QtQuickControls2.QQuickStyle.name()
if info["quick_style"] != "org.kde.skeuopear":
    bad.append(f"Qt Quick style resolved to {info['quick_style']!r}")
print(json.dumps({"info": info, "problems": bad}, indent=1))
sys.exit(1 if bad else 0)
