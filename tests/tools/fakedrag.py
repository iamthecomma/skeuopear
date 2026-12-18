#!/usr/bin/env python3
"""Left-button drag from (X0, Y0) to (X1, Y1) over MS ms (compositor logical px) through KWin's
org_kde_kwin_fake_input, in a NESTED test KWin only (its socket = $WAYLAND_DISPLAY in a test script; never the live
desktop: SAFETY S9). fakeclick.py's wire code; press, move in steps, hold, release (BUGW3: drag an app onto the Dock).
    fakedrag.py X0 Y0 X1 Y1 [MS]      env FAKEDRAG_HOLD=<s>: hold over the target before letting go (default 0.6)"""
import os, socket, struct, sys, time

sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))
next_id, BUF = [2], [b""]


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
    cb = new_id(); send(1, 0, u32(cb))
    events = []
    while True:
        while len(BUF[0]) >= 8:
            obj, op, size = struct.unpack("<IHH", BUF[0][:8])
            if len(BUF[0]) < size: break
            events.append((obj, op, BUF[0][8:size])); BUF[0] = BUF[0][size:]
            if obj == cb: return events
        BUF[0] += sock.recv(65536)


reg = new_id(); send(1, 1, u32(reg))
fake = None
for obj, op, data in roundtrip():
    if obj == reg and op == 0:
        name = struct.unpack("<I", data[:4])[0]
        ln = struct.unpack("<I", data[4:8])[0]
        iface = data[8:8 + ln - 1].decode()
        ver = struct.unpack("<I", data[8 + ((ln + 3) // 4) * 4:][:4])[0]
        if iface == "org_kde_kwin_fake_input":
            fake = new_id()
            send(reg, 0, u32(name) + string(iface) + u32(min(ver, 4)) + u32(fake))
if not fake:
    sys.exit("fakeclick: no org_kde_kwin_fake_input global")
send(fake, 0, string("skeuopear-test") + string("synthetic click in a nested test KWin"))
roundtrip()
x0, y0, x1, y1 = map(float, sys.argv[1:5])
ms = float(sys.argv[5]) if len(sys.argv) > 5 else 900
BTN_LEFT = 0x110
send(fake, 9, fixed(x0) + fixed(y0)); roundtrip()        # pointer_motion_absolute
time.sleep(0.3)
send(fake, 2, u32(BTN_LEFT) + u32(1)); roundtrip()        # pressed
time.sleep(0.15)
n = max(10, int(ms / 16))
for i in range(1, n + 1):
    t = i / n
    send(fake, 9, fixed(x0 + (x1 - x0) * t) + fixed(y0 + (y1 - y0) * t)); roundtrip()
    time.sleep(ms / 1000 / n)
time.sleep(float(os.environ.get("FAKEDRAG_HOLD", "0.6")))  # let the target see the hover (FEAT1: shot the drop gap)
send(fake, 2, u32(BTN_LEFT) + u32(0)); roundtrip()        # released
print(f"fakedrag: {x0:.0f},{y0:.0f} -> {x1:.0f},{y1:.0f}")
