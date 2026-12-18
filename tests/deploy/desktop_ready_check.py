#!/usr/bin/python3 -I
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Is the desktop really there after login? (BOOT1 2026-12-18: first login after INST3 had plasmashell running with
its top panel and folder view configured, yet no menu bar window and no desktop icons.) Read-only: it loads a KWin
script that only lists windows, and reads plasmashell's accessibility tree; it never moves, clicks or raises anything.
  desktop_ready_check.py [--json]       exit 0 = both checks pass (or skipped with a reason), 1 = a check failed
Checks
  panel_window   KWin has a plasmashell dock window at the top of a screen, 20-40 px high (the menu bar, h≈28)
  desktop_icons  ~/Desktop has entries -> at least one of their names is an accessible item of plasmashell
                 (the folder view loads its icons only once the screen is "UI ready"; the bug left it empty)
Not checked: what the icons look like, the bar's widgets, other screens' panels."""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

def sh(*cmd, timeout=15):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout.strip()


IFACE = "org.skeuopear.DesktopReady"
XML = f"""<node><interface name="{IFACE}"><method name="Window"><arg type="s" direction="in"/></method>
<method name="Done"/></interface></node>"""


def kwin_windows():
    """List KWin's windows with a KWin script that reports each one back to THIS process over D-Bus (callDBus to our
    unique bus name). Not the journal: KWin's script print/console output does not reach it on every setup (BOOT1)."""
    from gi.repository import Gio, GLib
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    wins, done = [], []

    def on_call(_c, _sender, _path, _iface, method, params, inv):
        if method == "Window":
            try:
                wins.append(json.loads(params.unpack()[0]))
            except ValueError:
                pass
        else:
            done.append(True)
        inv.return_value(None)

    reg = bus.register_object("/DesktopReady", Gio.DBusNodeInfo.new_for_xml(XML).interfaces[0], on_call, None, None)
    me = bus.get_unique_name()
    js = ("var ws = workspace.windowList(); for (var i = 0; i < ws.length; i++) { var w = ws[i], g = w.frameGeometry;"
          f" callDBus('{me}', '/DesktopReady', '{IFACE}', 'Window', JSON.stringify({{cls: String(w.resourceClass),"
          " dock: w.dock, desktop: w.desktopWindow, x: g.x, y: g.y, w: g.width, h: g.height,"
          f" out: w.output ? String(w.output.name) : ''}})); }} callDBus('{me}', '/DesktopReady', '{IFACE}', 'Done');")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(js)
    name = f"skeuo-desktop-ready-{os.getpid()}"

    def kwin(path, iface, method, args=None, sig=None):
        return bus.call_sync("org.kde.KWin", path, iface, method, GLib.Variant(sig, args) if sig else None,
                             None, Gio.DBusCallFlags.NONE, 10000, None)
    try:
        sid = kwin("/Scripting", "org.kde.kwin.Scripting", "loadScript", (f.name, name), "(ss)").unpack()[0]
        if sid < 0:
            return None, "KWin did not load the script"
        kwin(f"/Scripting/Script{sid}", "org.kde.kwin.Script", "run")
        ctx, deadline = GLib.MainContext.default(), time.time() + 5
        while not done and time.time() < deadline:
            ctx.iteration(False) or time.sleep(0.02)
    except GLib.Error as e:
        return None, f"KWin scripting failed: {e.message}"
    finally:
        try:
            kwin("/Scripting", "org.kde.kwin.Scripting", "unloadScript", (name,), "(s)")
        except GLib.Error:
            pass
        bus.unregister_object(reg)
        os.unlink(f.name)
    return wins, "" if wins else f"KWin script reported nothing ({'done' if done else 'timed out'})"


def check_panel():
    wins, err = kwin_windows()
    if wins is None or not wins:
        return False, err
    bars = [w for w in wins if w["cls"] == "plasmashell" and w["dock"] and 20 <= w["h"] <= 40]
    top = [w for w in bars if w["y"] == min(v["y"] for v in wins if v["out"] == w["out"]) or w["y"] == 0]
    shell = [f'{w["cls"]} dock={w["dock"]} {w["x"]},{w["y"]} {w["w"]}x{w["h"]}' for w in wins if w["cls"] == "plasmashell"]
    return bool(top), f"plasmashell windows: {shell}"


def desktop_dir():
    rc, out = sh("xdg-user-dir", "DESKTOP")
    return Path(out) if rc == 0 and out else Path.home() / "Desktop"


def check_icons():
    d = desktop_dir()
    entries = sorted(p for p in d.iterdir() if not p.name.startswith(".")) if d.is_dir() else []
    if not entries:
        return True, f"skipped: {d} has no entries"
    want = set()
    for p in entries:
        want |= {p.name, p.stem}
        if p.suffix == ".desktop":
            for line in p.read_text(errors="replace").splitlines():
                if line.startswith("Name="):
                    want.add(line[5:].strip())
                    break
    try:   # libatspi ABORTS the process when it cannot reach the accessibility bus: ask for its address first
        from gi.repository import Gio
        Gio.bus_get_sync(Gio.BusType.SESSION, None).call_sync(
            "org.a11y.Bus", "/org/a11y/bus", "org.a11y.Bus", "GetAddress", None, None, Gio.DBusCallFlags.NONE, 5000, None)
    except Exception as e:
        return False, f"no accessibility bus (org.a11y.Bus): {e}"
    try:
        import pyatspi
    except ImportError:
        return False, "pyatspi missing: cannot read plasmashell's items"
    desk = pyatspi.Registry.getDesktop(0)
    apps = [desk.getChildAtIndex(i) for i in range(desk.childCount)]
    shells = [a for a in apps if a is not None and (a.name or "").startswith("plasmashell")]
    if not shells:
        return False, "plasmashell is not on the accessibility bus"
    seen, stack, deadline = 0, list(shells), time.time() + 20
    while stack and time.time() < deadline and seen < 20000:
        node = stack.pop()
        seen += 1
        try:
            if (node.name or "") in want:
                return True, f"{len(entries)} entries in {d}; item '{node.name}' is drawn"
            stack.extend(node.getChildAtIndex(i) for i in range(min(node.childCount, 500)))
        except Exception:
            continue
    return False, f"{len(entries)} entries in {d} but none of them is an item of plasmashell ({seen} nodes read)"


def main():
    res = {}
    for name, fn in (("panel_window", check_panel), ("desktop_icons", check_icons)):
        try:
            ok, detail = fn()
        except Exception as e:
            ok, detail = False, f"error: {e!r}"
        res[name] = {"ok": ok, "detail": detail}
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        for k, v in res.items():
            print(f"{'OK  ' if v['ok'] else 'FAIL'} {k}: {v['detail']}")
    return 0 if all(v["ok"] for v in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
