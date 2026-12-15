#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R2F checks inside the nested KWin: FRAME_ETC=wild-frost DRIVER=driver-misc.py go.sh TAG x
1. frame.json cascade (ARCHITECTURE principle 3): with only a system frame.json ($XDG_CONFIG_DIRS, run.sh FRAME_ETC)
   a new window gets that recipe; after ~/.config/skeuopear/frame.json names another, the next window gets the user's.
   Evidence: the plugin's own log line "recipe <id> from <path>" for each window, plus a screenshot.
2. No button tooltip: the pointer rests on the close bead; the area below it 0.5 s vs 3 s later must be equal (no
   channel > 2; KWin shows a tooltip after ~0.7 s). Exit = failed checks; OUT/misc.txt. Kills only what it started (S2)."""
import os, re, subprocess, sys, time
from PIL import Image, ImageChops
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable; procs = []
LOG = os.environ["KWIN_LOG"]; ETC = os.environ.get("FRAME_ETC", "")
def kw(*a): return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()
def js(s): kw("js", s)
def spawn(*c): p = subprocess.Popen(list(c), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); return p
def place(t, x, y, w, h): js(f'for (const w of workspace.windowList()) if (w.caption == "{t}") {{ w.frameGeometry = {{x:{x}, y:{y}, width:{w}, height:{h}}}; workspace.activeWindow = w; }}')
def pointer(*xy): subprocess.run([PY, f"{HERE}/pointer.py", "move", *map(str, xy)], capture_output=True, timeout=20)
def recipes(): return re.findall(r"recipe \"?([^\"\s]+)\"? from \"?([^\"\s]+)", open(LOG, errors="replace").read())
log = []; bad = 0
def check(name, ok, info=""):
    global bad
    bad += not ok; log.append(f"{'ok  ' if ok else 'FAIL'} {name}{'  ' + info if info else ''}"); print(log[-1], flush=True)
time.sleep(2)
spawn(PY, f"{HERE}/backdrop.py"); time.sleep(2.5)
js('for (const w of workspace.windowList()) if (w.caption == "backdrop") { w.keepBelow = true; w.frameGeometry = {x:0, y:0, width:1440, height:900}; }')
user = os.path.join(os.environ["XDG_CONFIG_HOME"], "skeuopear/frame.json")
if ETC:
    check("no user frame.json, SKEUOPEAR_FRAME_RECIPE unset", not os.path.exists(user) and not os.environ.get("SKEUOPEAR_FRAME_RECIPE"))
    spawn(PY, f"{HERE}/testwin.py", "System pick", "560", "300", "#e9c46a"); time.sleep(2.5); place("System pick", 760, 120, 580, 330)
    got = recipes()   # loaded once per file (cached), so: the whole log up to now
    check(f"system frame.json alone picks {ETC!r}", any(r == ETC for r, _ in got) and not any(r == "skeuopear" for r, _ in got), f"log: {got}")
    os.makedirs(os.path.dirname(user), exist_ok=True); open(user, "w").write('{"recipe": "skeuopear"}\n')
    n1 = len(recipes())
    spawn(PY, f"{HERE}/testwin.py", "User pick", "560", "360", "#5aa4fb"); time.sleep(2.5); place("User pick", 200, 150, 600, 400)
    got = recipes()[n1:]
    check("user frame.json wins over the system one", any(r == "skeuopear" for r, _ in got), f"log: {got}")
    time.sleep(1); pointer(1300, 860); time.sleep(1); kw("shot", f"{OUT}/cascade.png")
else:
    spawn(PY, f"{HERE}/testwin.py", "User pick", "560", "360", "#5aa4fb"); time.sleep(2.5); place("User pick", 200, 150, 600, 400)
time.sleep(1)
bx, by = 200 + 18, 150 + 12           # close bead of the skeuopear frame at (200,150)
pointer(1300, 860); time.sleep(1); pointer(bx, by); time.sleep(0.5)
kw("shot", f"{OUT}/tip-0.5s.png"); time.sleep(2.5); kw("shot", f"{OUT}/tip-3s.png")
box = (bx - 40, by + 6, bx + 260, by + 90)
a = Image.open(f"{OUT}/tip-0.5s.png").convert("RGB").crop(box); b = Image.open(f"{OUT}/tip-3s.png").convert("RGB").crop(box)
d = max(c[1] for c in ImageChops.difference(a, b).getextrema())
check("no tooltip after 3 s on the close bead", d <= 2, f"max diff below the pointer = {d}")
pointer(1300, 860)
open(f"{OUT}/misc.txt", "w").write("\n".join(log) + f"\nfailed: {bad}\n")
for p in procs: p.terminate()
sys.exit(bad)
