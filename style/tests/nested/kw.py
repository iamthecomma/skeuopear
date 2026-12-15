#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Copied from R1D's nested kit (frame/ tests, ~/.cache/R1D/test) for the style app shots.
"""Drive the NESTED KWin (only ever run inside a nested run: its own session bus).
    kw.py js 'workspace.activeWindow.minimized = true'   run a KWin script snippet
    kw.py load EFFECT | unload EFFECT | loaded           effects over D-Bus
    kw.py shot OUT.png                                   one workspace screenshot
    kw.py burst OUTDIR SECONDS [X Y W H]                 screenshots as fast as KWin paints; OUTDIR/frames.txt = ms
Nested KWin runs with KWIN_WAYLAND_NO_PERMISSION_CHECKS=1, so ScreenShot2 answers us."""
import os, sys, tempfile, time
import dbus

bus = dbus.SessionBus()


def kwin(path, iface):
    return dbus.Interface(bus.get_object("org.kde.KWin", path), iface)


def grab(area=None):
    r, w = os.pipe()
    ss = kwin("/org/kde/KWin/ScreenShot2", "org.kde.KWin.ScreenShot2")
    opts = {"native-resolution": True}
    if area:
        meta = ss.CaptureArea(*[dbus.Int32(v) for v in area[:2]], *[dbus.UInt32(v) for v in area[2:]], opts, dbus.types.UnixFd(w))
    else:
        meta = ss.CaptureWorkspace(opts, dbus.types.UnixFd(w))
    os.close(w)
    data = b""
    with os.fdopen(r, "rb") as fh:
        while c := fh.read(1 << 20):
            data += c
    return meta, data


def save(meta, data, path):
    from PIL import Image
    W, H, st, fmt = int(meta["width"]), int(meta["height"]), int(meta["stride"]), int(meta["format"])
    Image.frombuffer("RGBA", (W, H), data, "raw", "BGRA" if fmt in (4, 5, 6) else "RGBA", st, 1).convert("RGB").save(path)


cmd = sys.argv[1]
if os.environ.get("NOSHOT") and cmd in ("shot", "burst"):  # frame-time pass: no captures (they force repaints)
    time.sleep(float(sys.argv[3]) if cmd == "burst" else 0); sys.exit(0)
if cmd == "js":
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False); f.write(sys.argv[2]); f.close()
    name = f"r1g{time.monotonic_ns()}"
    sc = kwin("/Scripting", "org.kde.kwin.Scripting")
    sid = sc.loadScript(f.name, name, signature="ss")
    kwin(f"/Scripting/Script{sid}", "org.kde.kwin.Script").run()
    time.sleep(0.3); sc.unloadScript(name); os.unlink(f.name)
elif cmd == "load":
    print(sys.argv[2], bool(kwin("/Effects", "org.kde.kwin.Effects").loadEffect(sys.argv[2])))
elif cmd == "unload":
    kwin("/Effects", "org.kde.kwin.Effects").unloadEffect(sys.argv[2])
elif cmd == "loaded":
    print(" ".join(kwin("/Effects", "org.freedesktop.DBus.Properties").Get("org.kde.kwin.Effects", "loadedEffects")))
elif cmd == "shot":
    save(*grab(), sys.argv[2])
elif cmd == "burst":
    out, secs = sys.argv[2], float(sys.argv[3])
    area = [int(v) for v in sys.argv[4:8]] or None
    os.makedirs(out, exist_ok=True)
    frames, t0 = [], time.monotonic()
    while time.monotonic() - t0 < secs:
        t = time.monotonic() - t0
        frames.append((t, *grab(area)))
    for n, (t, meta, data) in enumerate(frames):
        save(meta, data, f"{out}/{n:04d}.png")
    with open(f"{out}/frames.txt", "w") as fh:
        fh.writelines(f"{n:04d} {t * 1000:.0f}\n" for n, (t, *_r) in enumerate(frames))
    print(f"burst: {len(frames)} frames in {secs:g} s")
