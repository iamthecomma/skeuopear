#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""RVE driver, runs INSIDE the nested KWin (apps_cap.sh): other KDE apps' toolbars at a 1000 px wide window (does the
R2-3 toolbar sizing overflow them?). One full shot + a crop of the window's top 140 px per app. Kills only its own (S2)."""
import os, subprocess, sys, time
from PIL import Image
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
HOME = os.environ["APPHOME"]; STYLE = os.environ.get("STYLE", "")
APP_ENV = dict(os.environ, HOME=HOME, PWD=HOME)
if STYLE:
    APP_ENV["QT_STYLE_OVERRIDE"] = STYLE
X, Y, W, H = 200, 120, 1000, 620


def kw(*a):
    return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()


def run_app(name, cmd, match, wait=6):
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=open(f"{OUT}/{name}.log", "a"), env=APP_ENV, cwd=HOME)
    time.sleep(wait)
    for _ in range(2):
        kw("js", f'for (const w of workspace.windowList()) if (w.normalWindow && (w.resourceClass + " " + w.caption)'
           f'.toLowerCase().includes("{match}")) {{ w.frameGeometry = {{x:{X}, y:{Y}, width:{W}, height:{H}}}; workspace.activeWindow = w; }}')
        time.sleep(1.5)
    full = f"{OUT}/{name}-full.png"; kw("shot", full)
    Image.open(full).crop((X, Y, X + W, Y + 140)).save(f"{OUT}/{name}-top.png")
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
run_app("kwrite", ["kwrite", f"{HOME}/Documents/Notes.txt"], "kwrite")
run_app("ark", ["ark"], "ark")
run_app("khelpcenter", ["khelpcenter"], "help", wait=8)
run_app("keditbookmarks", ["keditbookmarks"], "bookmark")
run_app("konsole", ["konsole", "--separate", "--show-toolbars"], "konsole")
bd.terminate()
