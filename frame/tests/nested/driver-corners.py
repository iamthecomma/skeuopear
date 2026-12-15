#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""User corner radii (skeuopearrc [Frame], review 2 R2-1) inside the nested KWin: the default and every fallback must
draw exactly the recipe's own corners. DRIVER=driver-corners.py run.sh skeuopear OUT. Pixel crops of the active window's
four corners are compared (equal = no channel moves > 2):
  no file == 4/4 written live (--notify) == junk values ("abc", "nan", "") live == a fresh window after the file was
  deleted; 12/0 live must DIFFER (the setting reaches open windows). Every live transition is run three ways
  (R2F): both keys with ONE notify, each key with its own notify (TWO, what users do), and a plain file edit (no
  notify). Failures log each corner's largest channel difference. Exit = number of failed checks; OUT/corners.txt.
  MAXIMISED=1 (RVH): a maximised window stays open behind, through every change: its screen corners must not move (flush,
  no corners), and once un-maximised with 12/0 set it must match a fresh 12/0 window at the same place.
  UNMAX_ONLY=1 (R2F2): 12/0 set before the window opens, maximise + un-maximise, == fresh; nothing else.
  Square corners are also checked absolutely (R2F2): a 12/0 window's bottom corner pixels must be the client's own (a
  fresh 12/0 window had them 75 % covered, so live == fresh alone passed a wrong reference).
Kills only what it started (S2)."""
import os, subprocess, sys, time
from PIL import Image, ImageChops
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable; procs = []
RC = os.path.join(os.environ["XDG_CONFIG_HOME"], "skeuopearrc"); X, Y, W, H = 200, 150, 600, 400; SETTLE = 3.0
def kw(*a): return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()
def js(s): kw("js", s)
def spawn(*c): p = subprocess.Popen(list(c), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); return p
def place(t): js(f'for (const w of workspace.windowList()) if (w.caption == "{t}") {{ w.frameGeometry = {{x:{X}, y:{Y}, width:{W}, height:{H}}}; workspace.activeWindow = w; }}')
MODE = ["two"]
def write(top, bottom):
    if MODE[0] == "plain":   # a text editor's save: no KConfig, no notify
        tmp = RC + ".tmp"; open(tmp, "w").write(f"[Frame]\nBottomCornerRadius={bottom}\nTopCornerRadius={top}\n"); os.replace(tmp, RC); return
    pairs = (("TopCornerRadius", top), ("BottomCornerRadius", bottom))
    for i, (k, v) in enumerate(pairs):
        notify = MODE[0] == "two" or i == len(pairs) - 1
        subprocess.run(["kwriteconfig6", *(["--notify"] if notify else []), "--file", "skeuopearrc", "--group", "Frame", "--key", k, "--", v], check=True)
def corners(name):
    time.sleep(SETTLE); p = f"{OUT}/{name}.png"; kw("shot", p); im = Image.open(p).convert("RGB"); s = 28
    boxes = [(X - 4, Y - 4), (X + W - s + 4, Y - 4), (X - 4, Y + H - s + 4), (X + W - s + 4, Y + H - s + 4)]
    return [im.crop((x, y, x + s, y + s)) for x, y in boxes]
def screen_corners(name):
    time.sleep(SETTLE); p = f"{OUT}/{name}.png"; kw("shot", p); im = Image.open(p).convert("RGB"); s = 28
    return [im.crop((x, y, x + s, y + s)) for x, y in ((0, 0), (1440 - s, 0), (0, 900 - s), (1440 - s, 900 - s))]
MAX = os.environ.get("MAXIMISED") == "1"
UNMAX_ONLY = os.environ.get("UNMAX_ONLY") == "1"   # R2F2: 12/0 set before a window is maximised, then un-maximised
def diffs(a, b): return [max(c[1] for c in ImageChops.difference(i, j).getextrema()) for i, j in zip(a, b)]
def same(a, b): return all(d <= 2 for d in diffs(a, b))
log = []; bad = 0
def check(name, ok, a=None, b=None):
    global bad
    bad += not ok
    why = f"  (max diff TL TR BL BR = {diffs(a, b)})" if not ok and a is not None else ""
    log.append(f"{'ok  ' if ok else 'FAIL'} {name}{why}"); print(log[-1], flush=True)
def same_chk(name, a, b): check(name, same(a, b), a, b)
def square_chk(name, c):   # R2F2: a square bottom corner's 3 outermost pixels are the client's own (same column, 4 rows up)
    worst = 0
    for crop, xs in ((c[2], (4, 5)), (c[3], (22, 23))):
        for x, y in ((xs[0], 23), (xs[1], 23), (xs[1] if xs[0] == 22 else xs[0], 22)):
            a, b = crop.getpixel((x, y)), crop.getpixel((x, y - 4))
            worst = max(worst, max(abs(i - j) for i, j in zip(a, b)))
    check(f"{name}: square bottom corners are the client's pixels (max diff {worst})", worst <= 2)
time.sleep(2)
spawn(PY, f"{HERE}/backdrop.py"); time.sleep(2.5)
js('for (const w of workspace.windowList()) if (w.caption == "backdrop") { w.keepBelow = true; w.frameGeometry = {x:0, y:0, width:1440, height:900}; }')
check("no skeuopearrc at start", not os.path.exists(RC))
if UNMAX_ONLY:   # no live change at all: 12/0 is in place before the window opens; maximise, un-maximise, vs fresh
    write("12", "0")
    m = spawn(PY, f"{HERE}/testwin.py", "Corners U", "560", "360", "#5aa4fb"); time.sleep(2.5); place("Corners U")
    js('for (const w of workspace.windowList()) if (w.caption == "Corners U") { w.setMaximize(true, true); }'); time.sleep(1.5)
    js('for (const w of workspace.windowList()) if (w.caption == "Corners U") { w.setMaximize(false, false); }'); time.sleep(1)
    place("Corners U"); cu = corners("u-unmax-12-0"); square_chk("un-maximised 12/0", cu)
    m.terminate(); m.wait(); time.sleep(1)
    n = spawn(PY, f"{HERE}/testwin.py", "Corners N", "560", "360", "#5aa4fb"); time.sleep(2.5); place("Corners N")
    cn = corners("u-fresh-12-0"); square_chk("fresh 12/0", cn); same_chk("un-maximised (no live change) == fresh 12/0 window", cn, cu)
    open(f"{OUT}/corners.txt", "w").write("\n".join(log) + f"\nfailed: {bad}\n")
    for p in procs: p.terminate()
    sys.exit(bad)
if MAX:
    m = spawn(PY, f"{HERE}/testwin.py", "Corners M", "560", "360", "#5aa4fb"); time.sleep(2.5)
    js('for (const w of workspace.windowList()) if (w.caption == "Corners M") { w.setMaximize(true, true); }')
a = spawn(PY, f"{HERE}/testwin.py", "Corners A", "560", "360", "#5aa4fb"); time.sleep(2.5); place("Corners A")
base = corners("c-nofile")
if MAX:
    mbase = screen_corners("m-max-nofile")   # M inactive behind A, as in every later shot
write("4", "4"); same_chk("4/4 written == no file (default 4/4)", base, corners("c-4-4"))
write("12", "0"); c12 = corners("c-12-0"); check("12/0 reaches the open window", not same(base, c12)); square_chk("first live 12/0", c12)
check("12/0: top and bottom differ from each other's default", not same(base[:2], c12[:2]) and not same(base[2:], c12[2:]))
for mode in ("one", "two", "plain"):
    MODE[0] = mode
    write("4", "4"); same_chk(f"<{mode}> 4/4 live == default", base, corners(f"c-{mode}-4-4"))
    write("12", "0"); same_chk(f"<{mode}> 12/0 live", c12, corners(f"c-{mode}-12-0"))
    for junk in ("abc", "nan", "", "-3x"):
        tag = junk or "empty"
        write(junk, junk); same_chk(f"<{mode}> junk {junk!r} == recipe default", base, corners(f"c-{mode}-junk-{tag}"))
        write("12", "0"); same_chk(f"<{mode}> [{tag}] 12/0 again", c12, corners(f"c-{mode}-pre-{tag}"))
    if MAX:
        same_chk(f"<{mode}> maximised window's screen corners unchanged (12/0 now)", mbase, screen_corners(f"m-max-{mode}"))
MODE[0] = "two"
write("12", "0"); time.sleep(1)
live12 = corners("c-live-12-0-last"); square_chk("last live 12/0", live12)
a.terminate(); a.wait(); time.sleep(1)
if not MAX:   # (with M behind, the corner crops' outside pixels differ; the MAX branch has its own fresh check)
    f = spawn(PY, f"{HERE}/testwin.py", "Corners F", "560", "360", "#5aa4fb"); time.sleep(2.5); place("Corners F")
    cf = corners("c-fresh-12-0"); square_chk("fresh 12/0", cf)
    same_chk("live 12/0 (after every change) == a fresh 12/0 window", cf, live12)
    f.terminate(); f.wait(); time.sleep(1)
if MAX:   # un-maximise the window that lived through every change; a fresh 12/0 window at the same place is the reference
    js('for (const w of workspace.windowList()) if (w.caption == "Corners M") { w.setMaximize(false, false); }'); time.sleep(1)
    place("Corners M"); cm = corners("m-unmax-12-0"); square_chk("un-maximised 12/0", cm)
    m.terminate(); m.wait(); time.sleep(1)
    n = spawn(PY, f"{HERE}/testwin.py", "Corners N", "560", "360", "#5aa4fb"); time.sleep(2.5); place("Corners N")
    cn = corners("m-fresh-12-0"); same_chk("un-maximised after all changes == fresh 12/0 window", cn, cm)
    check("  ... and that is not the default 4/4", not same(base, cn))
    n.terminate(); n.wait(); time.sleep(1)
os.remove(RC); check("file deleted", not os.path.exists(RC))
spawn(PY, f"{HERE}/testwin.py", "Corners B", "560", "360", "#5aa4fb"); time.sleep(2.5); place("Corners B")
if not MAX:   # base had the maximised window behind it in MAX runs
    check("fresh window after the file was deleted == default", same(base, corners("c-deleted")))
open(f"{OUT}/corners.txt", "w").write("\n".join(log) + f"\nfailed: {bad}\n")
for p in procs: p.terminate()
sys.exit(bad)
