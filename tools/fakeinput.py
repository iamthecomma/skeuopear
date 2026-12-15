#!/usr/bin/env python3
"""Pure-Python Wayland client for KWin's org_kde_kwin_fake_input: synthetic TOUCH gestures in the NESTED
KWin only (its socket = $WAYLAND_DISPLAY inside tools/nested.sh; never run it against the live desktop).
    fakeinput.py swipe FINGERS X Y DX DY MS     N fingers down at (X,Y), move by (DX,DY) over MS ms, up
    fakeinput.py pinch FINGERS CX CY R0 R1 MS   fingers on a circle radius R0 -> R1 around (CX,CY)
Speaks the wire protocol directly (no pywayland on the host)."""
import math, os, socket, struct, sys, time

sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))
next_id = [2]
BUF = [b""]


def send(obj, op, payload=b""):
    sock.sendall(struct.pack("<IHH", obj, op, 8 + len(payload)) + payload)


def u32(v): return struct.pack("<I", v)
def fixed(v): return struct.pack("<i", int(round(v * 256)))


def string(s):
    b = s.encode() + b"\0"
    return u32(len(b)) + b + b"\0" * ((4 - len(b) % 4) % 4)


def new_id():
    i = next_id[0]; next_id[0] += 1; return i


def roundtrip():
    cb = new_id(); send(1, 0, u32(cb))  # wl_display.sync
    events = []
    while True:
        while len(BUF[0]) >= 8:
            obj, op, size = struct.unpack("<IHH", BUF[0][:8])
            if len(BUF[0]) < size: break
            events.append((obj, op, BUF[0][8:size])); BUF[0] = BUF[0][size:]
            if obj == cb: return events
        BUF[0] += sock.recv(65536)


reg = new_id(); send(1, 1, u32(reg))  # wl_display.get_registry
fake = None
for obj, op, data in roundtrip():
    if obj == reg and op == 0:  # global(name, interface, version)
        name = struct.unpack("<I", data[:4])[0]
        ln = struct.unpack("<I", data[4:8])[0]
        iface = data[8:8 + ln - 1].decode()
        ver = struct.unpack("<I", data[8 + ((ln + 3) // 4) * 4:][:4])[0]
        if iface == "org_kde_kwin_fake_input":
            fake = new_id()
            v = min(ver, 4)
            send(reg, 0, u32(name) + string(iface) + u32(v) + u32(fake))  # wl_registry.bind
if not fake:
    sys.exit("fakeinput: no org_kde_kwin_fake_input global")
send(fake, 0, string("r1g-motion-lab") + string("synthetic gestures in a nested test KWin"))
roundtrip()

DOWN, MOTION, UP, FRAME = 4, 5, 6, 8


def touch(op, i, x=None, y=None):
    send(fake, op, u32(i) + (fixed(x) + fixed(y) if x is not None else b""))


def run(points_at, n, ms):
    steps = max(2, int(ms / 8))
    p = points_at(0.0)
    for i in range(n): touch(DOWN, i, *p[i])
    send(fake, FRAME); roundtrip()
    t0 = time.monotonic()
    for k in range(1, steps + 1):
        p = points_at(k / steps)
        for i in range(n): touch(MOTION, i, *p[i])
        send(fake, FRAME); roundtrip()
        time.sleep(max(0.0, t0 + ms / 1000 * k / steps - time.monotonic()))
    for i in range(n): touch(UP, i)
    send(fake, FRAME); roundtrip()


cmd = sys.argv[1]
if cmd == "swipe":
    n, x, y, dx, dy, ms = int(sys.argv[2]), *map(float, sys.argv[3:8])
    run(lambda f: [(x + i * 40 + dx * f, y + dy * f) for i in range(n)], n, ms)
elif cmd == "pinch":
    n, cx, cy, r0, r1, ms = int(sys.argv[2]), *map(float, sys.argv[3:8])
    run(lambda f: [(cx + (r0 + (r1 - r0) * f) * math.cos(2 * math.pi * i / n), cy + (r0 + (r1 - r0) * f) * math.sin(2 * math.pi * i / n)) for i in range(n)], n, ms)
print("fakeinput: done", cmd)
