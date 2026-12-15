#!/usr/bin/env python3
"""Skeuopear motion "try it" panel (R2K, review 2 R2-5): runs INSIDE a nested test KWin only (own session bus).
Switches the GLOBAL animation speed (kdeglobals [KDE] AnimationDurationFactor = 1 / speed, then KWin reconfigure) and
drives the other windows: open, minimise, restore, maximise, full screen, close, desktop 1/2.
    trypanel.py                 the panel window (Portuguese, Dark)
    trypanel.py --speed 0.5     apply a speed and exit (tests)        trypanel.py --act maximize   one action and exit
Self-contained (PySide6 + dbus-python + kwriteconfig6), so a review pack's try button can start it as an app too.
Never run it against the live desktop: it refuses unless WAYLAND_DISPLAY names a nested socket (TRY_NESTED=1)."""
import os, subprocess, sys, tempfile, time

SPEEDS = [0.5, 0.75, 1.0, 1.25, 1.5]
# the final durations at 1x (ms), shown scaled under the buttons
DURS = [("abrir", 200), ("maximizar", 200), ("tela cheia", 336), ("gênio", 320)]
PANEL = "Skeuopear — velocidade das animações"

# --- KWin over the nested session bus ---------------------------------------------------------------------------
def _bus():
    import dbus
    return dbus, dbus.SessionBus()

def kwin_js(code):
    dbus, bus = _bus()
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False); f.write(code); f.close()
    sc = dbus.Interface(bus.get_object("org.kde.KWin", "/Scripting"), "org.kde.kwin.Scripting")
    name = f"trypanel{time.monotonic_ns()}"
    sid = sc.loadScript(f.name, name, signature="ss")
    dbus.Interface(bus.get_object("org.kde.KWin", f"/Scripting/Script{sid}"), "org.kde.kwin.Script").run()
    time.sleep(0.15); sc.unloadScript(name); os.unlink(f.name)

def set_speed(speed):
    factor = 1.0 / speed
    subprocess.run(["kwriteconfig6", "--file", "kdeglobals", "--group", "KDE", "--key", "AnimationDurationFactor",
                    f"{factor:.4f}", "--notify"], check=False)
    dbus, bus = _bus()
    try:
        dbus.Interface(bus.get_object("org.kde.KWin", "/KWin"), "org.kde.KWin").reconfigure()
    except Exception as e:                       # older KWin: the --notify alone is enough for the factor itself
        print("reconfigure:", e, file=sys.stderr)
    print(f"speed {speed}x -> AnimationDurationFactor {factor:.4f}", flush=True)

# target = the topmost normal window that is not the panel (minimised ones only for "restore")
PICK = """const others = workspace.stackingOrder.filter(w => w.normalWindow && !w.caption.startsWith("%s"));
const live = others.filter(w => !w.minimized); const w = live[live.length - 1];
const mins = others.filter(w => w.minimized); const m = mins[mins.length - 1];
""" % PANEL
ACTS = {
    "minimize": "if (w) w.minimized = true;",
    "restore": "if (m) { m.minimized = false; workspace.activeWindow = m; }",
    "maximize": "if (w) { const full = w.maximizeMode === 3; w.setMaximize(!full, !full); }",
    "fullscreen": "if (w) w.fullScreen = !w.fullScreen;",
    "close": "if (w) w.closeWindow();",
    "desk1": "workspace.currentDesktop = workspace.desktops[0];",
    "desk2": "if (workspace.desktops.length > 1) workspace.currentDesktop = workspace.desktops[1];",
    # the panel: always on top, on both desktops, top-right corner (Wayland ignores the app's own move())
    "keepabove": ('for (const p of workspace.stackingOrder) if (p.caption.startsWith("%s")) { p.keepAbove = true; '
                  'p.onAllDesktops = true; const g = p.frameGeometry, S = workspace.virtualScreenSize; '
                  'p.frameGeometry = {x: S.width - g.width - 8, y: 8, width: g.width, height: g.height}; }') % PANEL,
}
def act(name):
    kwin_js(PICK + ACTS[name])

def launch(cmd):
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=False)

# --- the panel -----------------------------------------------------------------------------------------------------
def panel():
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import (QApplication, QButtonGroup, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                                   QVBoxLayout, QWidget)
    app = QApplication(sys.argv)
    win = QWidget(); win.setWindowTitle(PANEL)
    lay = QVBoxLayout(win)
    t = QLabel("<b>Velocidade global das animações</b> — vale para todas (abrir, fechar, maximizar, tela cheia, "
               "gênio, trocar de mesa)"); t.setWordWrap(True); lay.addWidget(t)
    row = QHBoxLayout(); grp = QButtonGroup(win); grp.setExclusive(True)
    info = QLabel(); info.setWordWrap(True)
    def show(speed):
        info.setText("Agora <b>%s×</b> (%s): " % (fmt(speed), "mais lento" if speed < 1 else "normal" if speed == 1 else "mais rápido")
                     + " · ".join(f"{n} {round(ms / speed)} ms" for n, ms in DURS))
    def pick(speed):
        set_speed(speed); show(speed)
    for s in SPEEDS:
        b = QPushButton(fmt(s) + "×"); b.setToolTip("mais lento" if s < 1 else "normal" if s == 1 else "mais rápido")
        b.setCheckable(True); b.setChecked(s == 1.0); grp.addButton(b)
        b.clicked.connect(lambda _=False, s=s: pick(s)); row.addWidget(b)
    lay.addLayout(row); lay.addWidget(info); show(1.0)
    t = QLabel("<b>Janelas</b> — agem na última janela usada (ou use os botões da própria janela)"); t.setWordWrap(True); lay.addWidget(t)
    grid = QGridLayout()
    buttons = [("Dolphin", lambda: launch(["dolphin"])), ("Konsole", lambda: launch(["konsole"])),
               ("Janela de teste", lambda: launch([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "testwin.py"), "teste", "560", "380"])),
               ("Minimizar", lambda: act("minimize")), ("Desminimizar", lambda: act("restore")),
               ("Maximizar", lambda: act("maximize")), ("Tela cheia", lambda: act("fullscreen")),
               ("Fechar", lambda: act("close")), ("Mesa 1", lambda: act("desk1")), ("Mesa 2", lambda: act("desk2"))]
    for i, (t, fn) in enumerate(buttons):
        b = QPushButton(t); b.clicked.connect(fn); grid.addWidget(b, i // 5, i % 5)
    lay.addLayout(grid)
    t = QLabel("Para sair: feche a janela da mesa de teste. Nada aqui muda os ajustes do seu desktop (mas os arquivos no Dolphin são os seus de verdade)."); t.setWordWrap(True)
    lay.addWidget(t)
    win.setMinimumSize(620, 290); win.resize(620, 290); win.show()
    QTimer.singleShot(1200, lambda: act("keepabove"))
    sys.exit(app.exec())

def fmt(s):
    return ("%g" % s).replace(".", ",")

if __name__ == "__main__":
    if os.environ.get("TRY_NESTED") != "1":
        sys.exit("trypanel.py: only inside a nested test KWin (TRY_NESTED=1); never on the live desktop")
    a = sys.argv[1:]
    if a[:1] == ["--speed"]:
        set_speed(float(a[1]))
    elif a[:1] == ["--act"]:
        act(a[1])
    else:
        panel()
