#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R1D driver, runs INSIDE the nested KWin (run.sh): windows over a backdrop, screenshots (full, hover, maximised),
then the frame-time pass (client.py resize 600). Kills only processes it started (S2). Writes OUT/result.json."""
import json, os, re, subprocess, sys, time
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
V = os.environ["VARIANT"]; LOG = os.environ["KWIN_LOG"]; KW = int(os.environ["KWIN_PID"])
R = {"variant": V}; procs = []


def kw(*a):
    return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()


def js(s):
    kw("js", s)


def spawn(*cmd):
    p = subprocess.Popen(list(cmd), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); return p


def place(title, x, y, w, h):
    js(f'for (const w of workspace.windowList()) if (w.caption == "{title}") '
       f'w.frameGeometry = {{x:{x}, y:{y}, width:{w}, height:{h}}};')


def pointer(*xy):
    subprocess.run([PY, f"{HERE}/pointer.py", "move", *map(str, xy)], capture_output=True, timeout=20)


def kw_cpu_ms():
    f = open(f"/proc/{KW}/stat").read().rsplit(")", 1)[1].split()
    return (int(f[11]) + int(f[12])) * 1000 / os.sysconf("SC_CLK_TCK")


time.sleep(2)
spawn(PY, f"{HERE}/backdrop.py"); time.sleep(2.5)
js('for (const w of workspace.windowList()) if (w.caption == "backdrop") { w.keepBelow = true; w.frameGeometry = {x:0, y:0, width:1440, height:900}; }')
spawn(PY, f"{HERE}/testwin.py", "Inactive window", "460", "300", "#e9c46a"); time.sleep(2)
place("Inactive window", 830, 190, 470, 330)
spawn(PY, f"{HERE}/testwin.py", "Skeuopear frame", "640", "400", "#5aa4fb"); time.sleep(2.5)
place("Skeuopear frame", 110, 110, 660, 440); time.sleep(1); place("Skeuopear frame", 110, 110, 660, 440)
place("Inactive window", 830, 190, 470, 330)
js('for (const w of workspace.windowList()) if (w.caption == "Skeuopear frame") workspace.activeWindow = w;')
pointer(1300, 860); time.sleep(1.2)
kw("shot", f"{OUT}/full.png")
pointer(128, 122); time.sleep(0.8)          # over the close bead: the group shows its glyphs
kw("shot", f"{OUT}/hover.png")
pointer(1300, 860)
js('for (const w of workspace.windowList()) if (w.caption == "Skeuopear frame") w.setMaximize(true, true);'); time.sleep(1.5)
kw("shot", f"{OUT}/maximized.png")
js('for (const w of workspace.windowList()) if (w.caption == "Skeuopear frame") w.setMaximize(false, false);'); time.sleep(1)
procs.append(subprocess.Popen([PY, f"{HERE}/gtkwin.py"], stdout=subprocess.DEVNULL, stderr=open(f"{OUT}/gtkwin.log", "w"))); time.sleep(6)  # 3 s missed the window under load (RVB)
place("GTK 3 window", 300, 600, 560, 200)
kw("shot", f"{OUT}/gtk.png")
pointer(320, 620); time.sleep(0.8)
kw("shot", f"{OUT}/gtk-hover.png"); pointer(1300, 860)
if os.environ.get("ONLY_GTK"):
    for p in procs: p.terminate()
    sys.exit(0)

# frame-time pass: a client resizing itself every 16 ms for 600 steps, 3 runs
for p in procs[1:]:
    p.terminate()
time.sleep(1)
n0 = len(open(LOG, errors="replace").read())
R["resize"] = []
for rep in range(3):
    p = subprocess.Popen([PY, f"{HERE}/client.py", "resize", "600"], stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == "START"
    c0 = kw_cpu_ms(); line = p.stdout.readline(); c1 = kw_cpu_ms(); p.wait(300)
    d = json.loads(line); d["kwin_cpu_ms"] = round(c1 - c0, 1); R["resize"].append(d); time.sleep(1)
R["paint_timing"] = re.findall(r"paint-timing .*", open(LOG, errors="replace").read()[n0:])
for p in procs:
    p.terminate()
json.dump(R, open(f"{OUT}/result.json", "w"), indent=1)
