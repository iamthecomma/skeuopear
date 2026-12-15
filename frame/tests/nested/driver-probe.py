#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R2F2 probe: which scene item draws the odd bottom-right corner pixels of a 12/0 window? Dumps each frame corner's
outer 4x4 pixels (hex) for: fresh windows with several radii, a red-filled client, the window moved, inactive, a live
change, a client redraw (resize), un-maximise. DRIVER=driver-probe.py run.sh skeuopear OUT; OUT/probe.txt.
Kills only what it started (S2)."""
import os, subprocess, sys, time
from PIL import Image
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable; procs = []
RC = os.path.join(os.environ["XDG_CONFIG_HOME"], "skeuopearrc"); SETTLE = 2.0
G = [200, 150, 600, 400]
def kw(*a): return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()
def js(s): kw("js", s)
def spawn(*c, env=None):
    p = subprocess.Popen(list(c), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env); procs.append(p); return p
def place(t, g=None):
    x, y, w, h = g or G
    js(f'for (const w of workspace.windowList()) if (w.caption == "{t}") {{ w.frameGeometry = {{x:{x}, y:{y}, width:{w}, height:{h}}}; workspace.activeWindow = w; }}')
def write(top, bottom):
    for k, v in (("TopCornerRadius", top), ("BottomCornerRadius", bottom)):
        subprocess.run(["kwriteconfig6", "--notify", "--file", "skeuopearrc", "--group", "Frame", "--key", k, "--", v], check=True)
log = []
def dump(name, g=None):
    time.sleep(SETTLE); p = f"{OUT}/{name}.png"; kw("shot", p); im = Image.open(p).convert("RGB")
    x, y, w, h = g or G; r, b = x + w - 1, y + h - 1
    log.append(f"== {name}  frame {x},{y} {w}x{h}")
    for lab, (cx, cy, sx, sy) in (("TL", (x, y, 1, 1)), ("TR", (r, y, -1, 1)), ("BL", (x, b, 1, -1)), ("BR", (r, b, -1, -1))):
        rows = []
        for j in range(4):
            yy = cy + sy * j
            xs = sorted(cx + sx * i for i in range(4))
            rows.append(" ".join("%02x%02x%02x" % im.getpixel((xx, yy)) for xx in xs))
        log.append(f"  {lab}: " + " | ".join(rows))
    print("\n".join(log[-5:]), flush=True)
def win(title, fill=None):
    env = dict(os.environ)
    if fill:
        env["TESTWIN_FILL"] = fill
    p = spawn(PY, f"{HERE}/testwin.py", title, "560", "360", "#5aa4fb", env=env); time.sleep(2.5); place(title); return p
time.sleep(2)
spawn(PY, f"{HERE}/backdrop.py"); time.sleep(2.5)
js('for (const w of workspace.windowList()) if (w.caption == "backdrop") { w.keepBelow = true; w.frameGeometry = {x:0, y:0, width:1440, height:900}; }')
import dbus
log.append("effects: " + " ".join(str(e) for e in dbus.SessionBus().get_object("org.kde.KWin", "/Effects").Get("org.kde.kwin.Effects", "activeEffects", dbus_interface="org.freedesktop.DBus.Properties")))
a = win("P-default"); dump("p1-nofile-4-4")
write("12", "0"); dump("p2-live-12-0")
a.terminate(); a.wait(); time.sleep(1)
a = win("P-fresh"); dump("p3-fresh-12-0")
a.terminate(); a.wait(); time.sleep(1)
a = win("P-red", "#ff0000"); dump("p4-fresh-12-0-redfill")
g2 = [400, 300, 500, 300]; place("P-red", g2); dump("p5-moved-resized", g2)
o = win("P-other"); place("P-other", [900, 100, 300, 200]); dump("p6-red-inactive", g2)
o.terminate(); o.wait(); time.sleep(1)
place("P-red", g2)
js('for (const w of workspace.windowList()) if (w.caption == "P-red") { w.setMaximize(true, true); }'); time.sleep(1)
js('for (const w of workspace.windowList()) if (w.caption == "P-red") { w.setMaximize(false, false); }'); time.sleep(1)
place("P-red", g2); dump("p7-unmax", g2)
a.terminate(); a.wait(); time.sleep(1)
write("0", "0"); a = win("P-zero"); dump("p8-fresh-0-0")
a.terminate(); a.wait(); time.sleep(1)
write("12", "12"); a = win("P-twelve"); dump("p9-fresh-12-12")
a.terminate(); a.wait(); time.sleep(1)
write("0", "4"); a = win("P-0-4"); dump("p10-fresh-0-4")
a.terminate(); a.wait(); time.sleep(1)
open(f"{OUT}/probe.txt", "w").write("\n".join(log) + "\n")
for p in procs: p.terminate()
sys.exit(0)
