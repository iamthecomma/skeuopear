#!/usr/bin/env python3
"""R2DO driver, runs INSIDE the nested KWin (dolphin_cap.sh): Dolphin scenes, one full-screen shot each (native size,
for measuring) + a crop round the window. Kills only processes it started (S2). OUT/<scene>.png, OUT/result.json."""
import json, os, subprocess, sys, time
from PIL import Image
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
HOME = os.environ["APPHOME"]; STYLE = os.environ.get("STYLE", "")
APP_ENV = dict(os.environ, HOME=HOME, PWD=HOME)
if STYLE:
    APP_ENV["QT_STYLE_OVERRIDE"] = STYLE
R = {"variant": os.environ.get("VARIANT"), "shots": {}}
BOX = (200, 120, 1000, 620)
procs = []


def kw(*a):
    return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()


def spawn(cmd):
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=open(f"{OUT}/{os.path.basename(cmd[0])}.log", "a"),
                         env=APP_ENV, cwd=HOME)
    procs.append(p); return p


def place(match, x, y, w=0, h=0):
    geo = (f"w.frameGeometry = {{x:{x}, y:{y}, width:{w}, height:{h}}};" if w else
           f"w.frameGeometry = {{x:{x} - w.frameGeometry.width / 2, y:{y}, width:w.frameGeometry.width, height:w.frameGeometry.height}};")
    kw("js", f'for (const w of workspace.windowList()) if ((w.normalWindow || w.dialog) && (w.resourceClass + " " + w.caption)'
       f'.toLowerCase().includes("{match}")) {{ {geo} workspace.activeWindow = w; }}')
    time.sleep(1.2)


def shot(name, box):
    full = f"{OUT}/{name}-full.png"; kw("shot", full)
    x, y, w, h = box; m = 36
    Image.open(full).crop((max(0, x - m), max(0, y - m), min(1440, x + w + m), min(900, y + h + m))).save(f"{OUT}/{name}.png")
    R["shots"][name] = box


def stop(p):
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
only = os.environ.get("ONLY", "").split()
want = lambda n: not only or n in only

d = spawn(["dolphin", "--new-window", f"{HOME}/Documents"]); time.sleep(6)
place("dolphin", *BOX); place("dolphin", *BOX)
if want("icons"):
    shot("icons", BOX)
if want("properties"):
    g = subprocess.Popen(["gdbus", "call", "--session", "--dest", "org.freedesktop.FileManager1", "--object-path",
                    "/org/freedesktop/FileManager1", "--method", "org.freedesktop.FileManager1.ShowItemProperties",
                    f"['file://{HOME}/Documents/Letter to the bank.odt']", "r2do"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(5); procs.append(g); place("properties", 720, 140); place("properties", 720, 140)
    shot("properties", (390, 130, 660, 640))
    kw("js", 'for (const w of workspace.windowList()) if (w.caption.toLowerCase().includes("properties")) w.closeWindow();')
    time.sleep(1)
stop(d)
if want("details"):
    d = spawn(["dolphin", "--new-window", f"{HOME}/Projects"]); time.sleep(6)
    place("dolphin", *BOX); place("dolphin", *BOX); shot("details", BOX); stop(d)
if want("open"):
    p = spawn(["kdialog", "--title", "Open", "--getopenfilename", f"{HOME}/Documents"]); time.sleep(5)
    place("open", 220, 110, 1000, 640); shot("open", (220, 110, 1000, 640)); stop(p)
if want("save"):
    p = spawn(["kdialog", "--title", "Save As", "--getsavefilename", f"{HOME}/Documents/Untitled.txt"]); time.sleep(5)
    place("save as", 220, 110, 1000, 640); shot("save", (220, 110, 1000, 640)); stop(p)
def action(app, proc, name):
    """RVH: trigger a KXmlGui action through the window's D-Bus interface (no keys in the nested session)"""
    # not waited for: a modal dialog (KWrite Configure) holds the call open until it closes
    procs.append(subprocess.Popen(["gdbus", "call", "--session", "--dest", f"org.kde.{app}-{proc.pid}", "--object-path",
                                   f"/{app}/MainWindow_1", "--method", "org.kde.KMainWindow.activateAction", name],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))


# RVH: two more KDE dialogs with tab bars (segmented, blue selected segment inside dialogs)
if want("konsole-profile"):
    k = spawn(["konsole", "--separate", "--workdir", HOME]); time.sleep(5)
    action("konsole", k, "edit-current-profile"); time.sleep(4)
    place("edit profile", 220, 110, 1000, 640); shot("konsole-profile", (220, 110, 1000, 640)); stop(k)
if want("kwrite-config"):
    k = spawn(["kwrite", f"{HOME}/Documents/Notes.txt"]); time.sleep(5)
    action("kwrite", k, "options_configure"); time.sleep(4)
    place("configure", 220, 110, 1000, 640); shot("kwrite-config", (220, 110, 1000, 640)); stop(k)
bd.terminate()
for p in procs:
    if p.poll() is None:
        p.kill()
json.dump(R, open(f"{OUT}/result.json", "w"), indent=1)
