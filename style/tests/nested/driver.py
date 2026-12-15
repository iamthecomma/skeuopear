#!/usr/bin/env python3
"""R1E driver, runs INSIDE the nested KWin (run.sh): real KDE apps one at a time over a backdrop, one screenshot each,
cropped to the window (+ shadow margin). Kills only processes it started (S2). Writes OUT/<shot>.png + OUT/result.json."""
import json, os, subprocess, sys, time
from PIL import Image
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
V = os.environ["VARIANT"]; STYLE = os.environ["STYLE"]; HOME = os.environ["APPHOME"]
APP_ENV = dict(os.environ, HOME=HOME, QT_STYLE_OVERRIDE=STYLE, PWD=HOME)
R = {"variant": V, "style": STYLE, "shots": {}}
W, H = 1440, 900


def kw(*a):
    return subprocess.run([PY, f"{HERE}/kw.py", *a], capture_output=True, text=True, timeout=60).stdout.strip()


def js(s):
    kw("js", s)


def spawn(cmd, env=APP_ENV):
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=open(f"{OUT}/{os.path.basename(cmd[0])}.log", "a"),
                            env=env, cwd=HOME)


def place(match, x, y, w, h, dialog=False):
    kind = "(w.normalWindow || w.dialog)"
    geo = f"w.frameGeometry = {{x:{x}, y:{y}, width:{w}, height:{h}}};" if w else \
          f"w.frameGeometry = {{x:{x} - w.frameGeometry.width / 2, y:{y}, width:w.frameGeometry.width, height:w.frameGeometry.height}};"
    js(f'for (const w of workspace.windowList()) if ({kind} && (w.resourceClass + " " + w.caption).toLowerCase().includes("{match}")) '
       f'{{ {geo} workspace.activeWindow = w; }}')


def shot(name, box):
    full = f"{OUT}/{name}-full.png"; kw("shot", full)
    im = Image.open(full)
    x, y, w, h = box; m = 36
    im.crop((max(0, x - m), max(0, y - m), min(W, x + w + m), min(H, y + h + m))).save(f"{OUT}/{name}.png")
    os.unlink(full); R["shots"][name] = box


def app(name, cmd, match, box, wait, dialog=False, after=None):
    p = spawn(cmd); time.sleep(wait)
    x, y, w, h = box
    place(match, x, y, w, h, dialog); time.sleep(1.2)
    place(match, x, y, w, h, dialog); time.sleep(1.0)
    if after:
        after(); time.sleep(1.0)
    if not w:  # dialogs keep their own size: shoot a generous centred box
        shot(name, (x - 330, y - 10, 660, 420))
    else:
        shot(name, box)
    R.setdefault("rc", {})[name] = p.poll()
    p.terminate()
    try:
        p.wait(5)
    except subprocess.TimeoutExpired:
        p.kill()
    time.sleep(0.8)


time.sleep(2)
bd = subprocess.Popen([PY, f"{HERE}/backdrop.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(2.5)
js('for (const w of workspace.windowList()) if (w.caption == "backdrop") { w.keepBelow = true; w.frameGeometry = {x:0, y:0, width:1440, height:900}; }')

only = os.environ.get("ONLY", "").split()
plan = [
    ("dolphin", ["dolphin", "--new-window", f"{HOME}/Documents"], "dolphin", (200, 120, 1000, 620), 6),
    ("konsole", ["konsole", "--tabs-from-file", f"{OUT}/tabs.txt"], "konsole", (260, 150, 860, 520), 4),
    ("dialog-question", ["kdialog", "--title", "Save changes", "--yesnocancel",
                         "Do you want to save the changes you made to “Letter to the bank”?\n\nYour changes will be lost if you don’t save them."],
     "kdialog", (720, 240, 0, 0), 3, True),
    ("dialog-file", ["kdialog", "--title", "Open", "--getopenfilename", f"{HOME}/Documents"], "open", (220, 110, 1000, 640), 5),
    ("systemsettings", ["systemsettings"], "systemsettings", (180, 90, 1080, 700), 9),
    ("systemsettings-style", ["systemsettings", "kcm_style"], "systemsettings", (180, 90, 1080, 700), 9),
]
with open(f"{OUT}/tabs.txt", "w") as f:
    f.write("title: Documents;; workdir: %s;; command: bash --norc -c 'clear; ls -la --color=always; printf \"\\n\"; "
            "for i in 0 1 2 3 4 5 6 7; do printf \"\\e[3${i}m ███ \\e[0m\"; done; printf \"\\n\"; "
            "for i in 0 1 2 3 4 5 6 7; do printf \"\\e[9${i}m ███ \\e[0m\"; done; printf \"\\n\\n\\e[1mbold\\e[0m normal \\e[2mfaint\\e[0m\\n\"; exec bash --norc'\n" % f"{HOME}/Documents")
    f.write("title: Server;; workdir: %s;; command: bash --norc\n" % HOME)
for name, cmd, match, box, wait, *dlg in plan:
    if only and name not in only:
        continue
    app(name, cmd, match, box, wait, bool(dlg and dlg[0]))
bd.terminate()
json.dump(R, open(f"{OUT}/result.json", "w"), indent=1)
