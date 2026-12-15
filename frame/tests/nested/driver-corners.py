#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""User corner radii (skeuopearrc [Frame], review 2 R2-1) inside the nested KWin: the default and every fallback must
draw exactly the recipe's own corners. DRIVER=driver-corners.py run.sh skeuopear OUT. Pixel crops of the active window's
four corners are compared (equal = no channel moves > 2):
  no file == 4/4 written live (--notify) == junk values ("abc", "nan", "") live == a fresh window after the file was
  deleted; 12/0 live must DIFFER (the setting reaches open windows). Exit = number of failed checks; OUT/corners.txt.
Kills only what it started (S2)."""
import os, subprocess, sys, time
from PIL import Image, ImageChops
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable; procs = []
RC = os.path.join(os.environ["XDG_CONFIG_HOME"], "skeuopearrc"); X, Y, W, H = 200, 150, 600, 400; SETTLE = 3.0
def kw(*a): return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()
def js(s): kw("js", s)
def spawn(*c): p = subprocess.Popen(list(c), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); return p
def place(t): js(f'for (const w of workspace.windowList()) if (w.caption == "{t}") {{ w.frameGeometry = {{x:{X}, y:{Y}, width:{W}, height:{H}}}; workspace.activeWindow = w; }}')
def write(top, bottom):
    for k, v in (("TopCornerRadius", top), ("BottomCornerRadius", bottom)):
        subprocess.run(["kwriteconfig6", "--notify", "--file", "skeuopearrc", "--group", "Frame", "--key", k, "--", v], check=True)
def corners(name):
    time.sleep(SETTLE); p = f"{OUT}/{name}.png"; kw("shot", p); im = Image.open(p).convert("RGB"); s = 28
    boxes = [(X - 4, Y - 4), (X + W - s + 4, Y - 4), (X - 4, Y + H - s + 4), (X + W - s + 4, Y + H - s + 4)]
    return [im.crop((x, y, x + s, y + s)) for x, y in boxes]
def same(a, b): return all(max(c[1] for c in ImageChops.difference(i, j).getextrema()) <= 2 for i, j in zip(a, b))
log = []; bad = 0
def check(name, ok):
    global bad
    bad += not ok; log.append(f"{'ok  ' if ok else 'FAIL'} {name}"); print(log[-1], flush=True)
time.sleep(2)
spawn(PY, f"{HERE}/backdrop.py"); time.sleep(2.5)
js('for (const w of workspace.windowList()) if (w.caption == "backdrop") { w.keepBelow = true; w.frameGeometry = {x:0, y:0, width:1440, height:900}; }')
check("no skeuopearrc at start", not os.path.exists(RC))
a = spawn(PY, f"{HERE}/testwin.py", "Corners A", "560", "360", "#5aa4fb"); time.sleep(2.5); place("Corners A")
base = corners("c-nofile")
write("4", "4"); check("4/4 written == no file (default 4/4)", same(base, corners("c-4-4")))
write("12", "0"); c12 = corners("c-12-0"); check("12/0 reaches the open window", not same(base, c12))
check("12/0: top and bottom differ from each other's default", not same(base[:2], c12[:2]) and not same(base[2:], c12[2:]))
for junk in ("abc", "nan", "", "-3x"):
    tag = junk or "empty"
    write("12", "0"); check(f"[{tag}] 12/0 again first", same(c12, corners(f"c-pre-{tag}")))
    write(junk, junk); check(f"junk {junk!r} == recipe default", same(base, corners(f"c-junk-{tag}")))
write("12", "0"); time.sleep(1)
a.terminate(); a.wait(); time.sleep(1)
os.remove(RC); check("file deleted", not os.path.exists(RC))
spawn(PY, f"{HERE}/testwin.py", "Corners B", "560", "360", "#5aa4fb"); time.sleep(2.5); place("Corners B")
check("fresh window after the file was deleted == default", same(base, corners("c-deleted")))
open(f"{OUT}/corners.txt", "w").write("\n".join(log) + f"\nfailed: {bad}\n")
for p in procs: p.terminate()
sys.exit(bad)
