#!/usr/bin/env python3
"""Touchpad-like scroll at (X, Y) through KWin's org_kde_kwin_fake_input (axis = pixel deltas, no wheel clicks), in a
NESTED test KWin only (SAFETY S9). PERF2: replays a two-finger flick so the view's frame times can be measured.
    fakescroll.py X Y [N=60] [DELTA=12] [MS=8]   N axis events of DELTA px, MS apart (125 Hz like a Mac trackpad)"""
import os, socket, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))
next_id, BUF = [2], [b""]
def send(obj, op, payload=b""): sock.sendall(struct.pack("<IHH", obj, op, 8 + len(payload)) + payload)
def u32(v): return struct.pack("<I", v)
def fixed(v): return struct.pack("<i", int(round(v * 256)))
def string(s):
    b = s.encode() + b"\0"; return u32(len(b)) + b + b"\0" * ((4 - len(b) % 4) % 4)
def new_id():
    i = next_id[0]; next_id[0] += 1; return i
def roundtrip():
    cb = new_id(); send(1, 0, u32(cb))
    while True:
        while len(BUF[0]) >= 8:
            obj, op, size = struct.unpack("<IHH", BUF[0][:8])
            if len(BUF[0]) < size: break
            ev = (obj, op, BUF[0][8:size]); BUF[0] = BUF[0][size:]
            yield ev
            if obj == cb: return
        BUF[0] += sock.recv(65536)
reg = new_id(); send(1, 1, u32(reg)); fake = None
for obj, op, data in list(roundtrip()):
    if obj == reg and op == 0:
        name = struct.unpack("<I", data[:4])[0]; ln = struct.unpack("<I", data[4:8])[0]
        iface = data[8:8 + ln - 1].decode(); ver = struct.unpack("<I", data[8 + ((ln + 3) // 4) * 4:][:4])[0]
        if iface == "org_kde_kwin_fake_input":
            fake = new_id(); send(reg, 0, u32(name) + string(iface) + u32(min(ver, 4)) + u32(fake))
if not fake: sys.exit("fakescroll: no org_kde_kwin_fake_input global")
send(fake, 0, string("skeuopear-test") + string("synthetic scroll in a nested test KWin")); list(roundtrip())
x, y = float(sys.argv[1]), float(sys.argv[2])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 60
d = float(sys.argv[4]) if len(sys.argv) > 4 else 12
ms = float(sys.argv[5]) if len(sys.argv) > 5 else 8
send(fake, 9, fixed(x) + fixed(y)); list(roundtrip()); time.sleep(0.3)
print(f"fakescroll-start {time.strftime('%H:%M:%S')}.{int(time.time()*1000)%1000:03d}", flush=True)
for i in range(n):
    send(fake, 3, u32(0) + fixed(d)); list(roundtrip()); time.sleep(ms / 1000)   # axis vertical
print(f"fakescroll-end {time.strftime('%H:%M:%S')}.{int(time.time()*1000)%1000:03d} n={n} d={d} ms={ms}", flush=True)
