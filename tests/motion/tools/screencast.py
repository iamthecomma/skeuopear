#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""LPAD2: start a KWin screencast (zkde_screencast_unstable_v1) of a NESTED test KWin and keep it open until killed.
    WAYLAND_DISPLAY=<nested socket> screencast.py X Y W H SCALE   -> prints "node N" (PipeWire node id), then waits
Region in logical pixels; SCALE = recording scale (0.5 = half the logical size). Raw wire protocol (no client library),
like the motion tools' fake-input clients; needs KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 on the test KWin (run.sh sets it).
Record it with:  gst-launch-1.0 pipewiresrc path=N do-timestamp=true ! videoconvert ! ... (KWin sends a frame only when
the screen changed: the buffer times are the compositor's own frames)."""
import os, socket, struct, sys, signal

x, y, w, h = (int(v) for v in sys.argv[1:5]); scale = float(sys.argv[5])
sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))
next_id, BUF = [2], [b""]
def send(obj, op, payload=b""): sock.sendall(struct.pack("<IHH", obj, op, 8 + len(payload)) + payload)
def u32(v): return struct.pack("<I", v)
def i32(v): return struct.pack("<i", v)
def fixed(v): return struct.pack("<i", int(round(v * 256)))
def string(s):
    b = s.encode() + b"\0"
    return u32(len(b)) + b + b"\0" * ((4 - len(b) % 4) % 4)
def new_id():
    i = next_id[0]; next_id[0] += 1; return i
def read_events(until):
    while True:
        while len(BUF[0]) >= 8:
            obj, op, size = struct.unpack("<IHH", BUF[0][:8])
            if len(BUF[0]) < size: break
            ev = (obj, op, BUF[0][8:size]); BUF[0] = BUF[0][size:]
            if until(ev): return ev
        d = sock.recv(65536)
        if not d: sys.exit("screencast: compositor closed the connection")
        BUF[0] += d

reg = new_id(); send(1, 1, u32(reg))
cb = new_id(); send(1, 0, u32(cb))
globs = {}
def on_global(ev):
    obj, op, data = ev
    if obj == reg and op == 0:
        name = struct.unpack("<I", data[:4])[0]; ln = struct.unpack("<I", data[4:8])[0]
        iface = data[8:8 + ln - 1].decode(); ver = struct.unpack("<I", data[8 + ((ln + 3) // 4) * 4:][:4])[0]
        globs.setdefault(iface, (name, ver))
    return obj == cb
read_events(on_global)
if "zkde_screencast_unstable_v1" not in globs: sys.exit("screencast: no zkde_screencast_unstable_v1 global")
name, ver = globs["zkde_screencast_unstable_v1"]
if ver < 3: sys.exit(f"screencast: zkde_screencast v{ver} has no stream_region")
sc = new_id(); send(reg, 0, u32(name) + string("zkde_screencast_unstable_v1") + u32(min(ver, 4)) + u32(sc))
st = new_id()
send(sc, 4, u32(st) + i32(x) + i32(y) + u32(w) + u32(h) + fixed(scale) + u32(1))   # stream_region, pointer hidden
ev = read_events(lambda e: e[0] == st or (e[0] == 1 and e[1] == 0))   # wl_display.error (op 1 = delete_id)
if ev[0] == 1: sys.exit(f"screencast: protocol error {ev[2]!r}")
if ev[1] == 1:
    print(f"node {struct.unpack('<I', ev[2][:4])[0]}", flush=True)
else:
    sys.exit(f"screencast: stream event {ev[1]} {ev[2]!r}")
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
read_events(lambda e: e[0] == st)   # closed/failed ends it; else runs until killed
print("screencast: stream closed", flush=True)
