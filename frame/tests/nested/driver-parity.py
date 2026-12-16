#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""RVK: a red-filled 12/0 window placed so its bottom-right device pixel is odd/odd, even/even, even/odd, odd/even
(the 4 positions in a 2x2 shader quad). Each square bottom corner's 3 outermost pixels must equal the client's pixel
4 rows up in the same column (column 0 holds testwin's grid line; R2F2: KWin 6.8's fwidth AA made some 75 % covered).
DRIVER=driver-parity.py run.sh skeuopear OUT; OUT/parity.txt, exit = number of bad positions. Kills only what it started (S2)."""
import os, subprocess, sys, time
from PIL import Image
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable; procs = []
def kw(*a): return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()
def js(s): kw("js", s)
def spawn(*c, env=None):
    p = subprocess.Popen(list(c), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env); procs.append(p); return p
for k, v in (("TopCornerRadius", "12"), ("BottomCornerRadius", "0")):
    subprocess.run(["kwriteconfig6", "--file", "skeuopearrc", "--group", "Frame", "--key", k, "--", v], check=True)
time.sleep(2)
spawn(PY, f"{HERE}/backdrop.py"); time.sleep(2.5)
js('for (const w of workspace.windowList()) if (w.caption == "backdrop") { w.keepBelow = true; w.frameGeometry = {x:0, y:0, width:1440, height:900}; }')
spawn(PY, f"{HERE}/testwin.py", "Parity", "560", "360", "#5aa4fb", env=dict(os.environ, TESTWIN_FILL="#ff0000"))
time.sleep(2.5)
log = []; bad = 0
for name, (x, y) in (("odd-odd", (200, 150)), ("even-even", (201, 151)), ("even-odd", (201, 150)), ("odd-even", (200, 151))):
    w, h = 600, 400
    js(f'for (const w of workspace.windowList()) if (w.caption == "Parity") {{ w.frameGeometry = {{x:{x}, y:{y}, width:{w}, height:{h}}}; workspace.activeWindow = w; }}')
    time.sleep(2.0); p = f"{OUT}/parity-{name}.png"; kw("shot", p); im = Image.open(p).convert("RGB")
    r, b = x + w - 1, y + h - 1
    hexp = lambda q: "%02x%02x%02x" % im.getpixel(q)
    pts = {"BR": ((r, b), (r - 1, b), (r, b - 1)), "BL": ((x, b), (x + 1, b), (x, b - 1))}
    px = {lab: [hexp(q) for q in qs] for lab, qs in pts.items()}
    ok = all(im.getpixel(q) == im.getpixel((q[0], q[1] - 4)) for qs in pts.values() for q in qs); bad += not ok
    log.append(f"{'ok  ' if ok else 'FAIL'} BR device pixel ({r},{b}) {name}: BR corner,left,up {px['BR']}  BL {px['BL']}")
    print(log[-1], flush=True)
open(f"{OUT}/parity.txt", "w").write("\n".join(log) + f"\nbad: {bad}\n")
for p in procs: p.terminate()
sys.exit(bad)
