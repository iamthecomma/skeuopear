#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""STYLE1 driver, runs INSIDE the nested KWin (style1_cap.sh): each app in $APPS at QT_SCALE_FACTOR=$APPSCALE, one full
shot + the window's top 160 px (toolbar spacing audit) per app. Konsole also gets a second tab. Kills only its own (S2)."""
import os, subprocess, sys, time
from PIL import Image
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
HOME = os.environ["APPHOME"]; STYLE = os.environ.get("STYLE", ""); SCALE = os.environ.get("APPSCALE", "1")
APP_ENV = dict(os.environ, HOME=HOME, PWD=HOME, QT_SCALE_FACTOR=SCALE)
if STYLE:
    APP_ENV["QT_STYLE_OVERRIDE"] = STYLE
X, Y, W, H = 120, 60, 1100, 700
CMDS = {"kwrite": (["kwrite", f"{HOME}/Documents/Notes.txt"], "kwrite"), "ark": (["ark"], "ark"),
        "systemsettings": (["systemsettings", "kcm_style"], "settings"),
        "konsole": (["konsole", "--separate", "--show-toolbars"], "konsole"),
        "dolphin": (["dolphin", "--new-window", f"{HOME}/Documents"], "dolphin"),
        # STYLE2: About window (D2/sozinho.2: the app name in CMU Serif), opened through the KXmlGui action over D-Bus
        "kwrite-about": (["kwrite", f"{HOME}/Documents/Notes.txt"], "kwrite")}


def open_about():
    import dbus
    bus = dbus.SessionBus()
    for n in bus.list_names():
        if str(n).startswith("org.kde.kwrite"):
            for path in ("/kwrite/MainWindow_1", "/kwrite/KWrite_1", "/MainWindow_1"):
                try:
                    dbus.Interface(bus.get_object(n, path), "org.kde.KMainWindow").activateAction("help_about_app")
                    return path
                except dbus.DBusException:
                    pass
    return None


def kw(*a):
    return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()


def run_app(name, wait=7):
    cmd, match = CMDS[name]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=open(f"{OUT}/{name}.log", "a"), env=APP_ENV, cwd=HOME)
    time.sleep(wait)
    for _ in range(2):
        kw("js", f'for (const w of workspace.windowList()) if (w.normalWindow && (w.resourceClass + " " + w.caption)'
           f'.toLowerCase().includes("{match}")) {{ w.frameGeometry = {{x:{X}, y:{Y}, width:{W}, height:{H}}}; workspace.activeWindow = w; }}')
        time.sleep(1.5)
    if name == "kwrite-about":
        print("about via", open_about(), flush=True); time.sleep(2.5)
    full = f"{OUT}/{name}-full.png"; kw("shot", full)
    Image.open(full).crop((X - 20, Y - 20, X + W + 20, Y + 180)).save(f"{OUT}/{name}-top.png")
    p.terminate()
    try:
        p.wait(5)
    except subprocess.TimeoutExpired:
        p.kill()
    time.sleep(0.8)


time.sleep(2)
bd = subprocess.Popen([PY, f"{HERE}/backdrop.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(2.5)
kw("js", 'for (const w of workspace.windowList()) if (w.caption == "backdrop") { w.keepBelow = true; w.frameGeometry = {x:0, y:0, width:1440, height:900}; }')
for a in os.environ.get("APPS", "kwrite ark systemsettings konsole dolphin").split():
    run_app(a)
bd.terminate()
