#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R3W proof, GTK 3 part: with the module (GTK_MODULES=skeuopear-wheel-focus) a wheel over an unfocused GtkScale,
GtkSpinButton or GtkComboBox leaves its value and scrolls the GtkScrolledWindow under it; once it has the focus the
wheel changes it; a scroll bar keeps the wheel; skeuopearrc [Input] WheelNeedsFocus=false = stock GTK.
Headless: a private Broadway display (broadwayd, ships with gtk3); no images are drawn (glycin needs bwrap). Events go through Gtk.propagate_event from the
control (GTK's own bubbling to the parents, as gtk_main_do_event does after picking the widget under the pointer);
"clicked" = grab_focus() (a synthetic click on a scale would also move its value). Not checked: a real compositor.
  python3 tests/wheel_focus_gtk.py [MODULE.so]   (default: the image's module by name)   exit = failed checks"""
import json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))


def child(mode, module):
    cfg = tempfile.mkdtemp(prefix="skeuo-gtkwheel-")
    os.environ["XDG_CONFIG_HOME"] = cfg
    if mode == "off":
        with open(os.path.join(cfg, "skeuopearrc"), "w") as f:
            f.write("[Input]\nWheelNeedsFocus=false\n")
    os.environ["GTK_MODULES"] = module
    os.environ["GTK_THEME"] = "Adwaita"   # built into libgtk: no theme files
    import gi
    gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
    from gi.repository import Gdk, Gtk
    Gtk.init([])
    # draw no images at all (window never paints, no CSS images): Fedora 45's gdk-pixbuf decodes through glycin, which sandboxes each decode with bwrap,
    # and a container without namespaces makes GTK abort on its first icon (CI 50011461343). The wheel logic needs none.
    css = Gtk.CssProvider(); css.load_from_data(b"* { -gtk-icon-source: none; background-image: none; }")
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
    win = Gtk.Window(); win.set_default_size(320, 240)
    win.connect("draw", lambda *a: True)   # never paint (icons would be decoded: see the CSS note below)
    sw = Gtk.ScrolledWindow(); win.add(sw)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); sw.add(box)
    field = Gtk.Entry()
    scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1); scale.set_value(50)
    spin = Gtk.SpinButton.new_with_range(0, 100, 1); spin.set_value(50)
    combo = Gtk.ComboBoxText()
    for t in "abcdef":
        combo.append_text(t)
    combo.set_active(2)
    pad = Gtk.Box(); pad.set_size_request(1, 1200)
    for w in (field, scale, spin, combo, pad):
        box.pack_start(w, False, False, 0)
    win.show_all()

    def spin_loop(t=0.3):
        end = time.time() + t
        while time.time() < end:
            while Gtk.events_pending():
                Gtk.main_iteration_do(False)
            time.sleep(0.01)
    spin_loop(0.5)
    vadj = sw.get_vadjustment()
    seat = Gdk.Display.get_default().get_default_seat()

    def wheel(w, n=3):
        for _ in range(n):
            ev = Gdk.Event.new(Gdk.EventType.SCROLL)
            ev.scroll.window = win.get_window(); ev.scroll.direction = Gdk.ScrollDirection.DOWN
            ev.scroll.send_event = 1; ev.set_device(seat.get_pointer())
            Gtk.propagate_event(w, ev)
            spin_loop(0.05)
        spin_loop(0.3)
    get = {"scale": scale.get_value, "spin": spin.get_value, "combo": combo.get_active}
    put = {"scale": lambda: scale.set_value(50), "spin": lambda: spin.set_value(50), "combo": lambda: combo.set_active(2)}
    res = {"part": "gtk3", "mode": mode, "module": module, "controls": {},
           "module_loaded": any("skeuopear-wheel-focus" in l for l in open("/proc/self/maps"))}
    for name, w in (("scale", scale), ("spin", spin), ("combo", combo)):
        vadj.set_value(0); field.grab_focus(); put[name](); spin_loop(0.1)
        v0, s0 = get[name](), vadj.get_value()
        wheel(w)
        c = {"unfocused": {"value": [v0, get[name]()], "view": [s0, vadj.get_value()]}}
        vadj.set_value(0); put[name](); w.grab_focus(); spin_loop(0.1)
        v1 = get[name]()
        wheel(w)
        c["clicked"] = {"value": [v1, get[name]()]}
        res["controls"][name] = c
    bar = sw.get_vscrollbar()   # a scroll bar keeps the wheel without focus
    vadj.set_value(0); field.grab_focus(); spin_loop(0.1)
    wheel(bar)
    res["scrollbar_unfocused_view"] = [0, vadj.get_value()]
    return res


def main():
    if len(sys.argv) > 3 and sys.argv[1] == "--child":
        print("RESULT " + json.dumps(child(sys.argv[2], sys.argv[3]))); return 0
    module = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "skeuopear-wheel-focus"
    rt = tempfile.mkdtemp(prefix="skeuo-bw-"); os.chmod(rt, 0o700)
    env = dict(os.environ, XDG_RUNTIME_DIR=rt, GDK_BACKEND="broadway", BROADWAY_DISPLAY=":17")
    if subprocess.run(["bwrap", "--unshare-all", "--ro-bind", "/usr", "/usr", "true"], capture_output=True).returncode:
        # no namespaces here (CI container): glycin's icon decoding would abort GTK -> unsandboxed stand-in (test only)
        env["PATH"] = os.path.join(HERE, "lib/nosandbox") + os.pathsep + env.get("PATH", "")
        print("note: bwrap unusable here, glycin loaders run through tests/lib/nosandbox/bwrap")
    bw = subprocess.Popen(["broadwayd", ":17"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    fails, results = 0, []
    try:
        for mode in ("on", "off"):
            p = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", mode, module], env=env,
                               capture_output=True, text=True, timeout=120)
            line = next((l for l in p.stdout.splitlines() if l.startswith("RESULT ")), None)
            if not line:
                print(f"FAIL gtk3/{mode}: no result (exit {p.returncode}) {p.stderr[-500:]}"); fails += 1; continue
            r = json.loads(line[7:]); results.append(r)
            checks = [(r["module_loaded"], f"gtk3/{mode}: module loaded")]
            for n, c in r["controls"].items():
                u, k = c["unfocused"], c["clicked"]
                if mode == "on":
                    checks += [(u["value"][0] == u["value"][1], f"gtk3/on {n}: unfocused wheel leaves value {u['value']}"),
                               (u["view"][1] > u["view"][0], f"gtk3/on {n}: unfocused wheel scrolls the view {u['view']}")]
                else:
                    checks.append((u["value"][0] != u["value"][1], f"gtk3/off {n}: stock, unfocused wheel changes {u['value']}"))
                checks.append((k["value"][0] != k["value"][1], f"gtk3/{mode} {n}: focused, the wheel changes it {k['value']}"))
            checks.append((r["scrollbar_unfocused_view"][1] > 0, f"gtk3/{mode}: scroll bar keeps the wheel {r['scrollbar_unfocused_view']}"))
            for ok, t in checks:
                fails += not ok; print(("ok   " if ok else "FAIL ") + t)
    finally:
        bw.terminate()   # our own child only
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as f:
            json.dump(results, f, indent=1)
    print(f"failed: {fails}")
    return fails


if __name__ == "__main__":
    sys.exit(main())
