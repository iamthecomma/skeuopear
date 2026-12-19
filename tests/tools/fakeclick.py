#!/usr/bin/env python3
"""Left click at (X, Y) (compositor logical px) through KWin's org_kde_kwin_fake_input, in a NESTED test KWin only
(its socket = $WAYLAND_DISPLAY in a test script; never the live desktop: SAFETY S9). Same wire code as
tests/motion/tools/fakeinput.py (touch gestures), here: pointer_motion_absolute + button (+ keyboard_key for a held modifier).
    fakeclick.py X Y [alt] [double] [right] [move]   move = only move the pointer there (hover, INTEG1); alt = Alt held during the click (Option-click); double = two clicks 120 ms
    apart; right = right button (context menus)"""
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
x, y = float(sys.argv[1]), float(sys.argv[2])
send(fake, 9, fixed(x) + fixed(y)); roundtrip()          # pointer_motion_absolute
time.sleep(0.3)
if "move" in sys.argv[3:]:
    print(f"fakeclick: moved to {x:.0f},{y:.0f}"); sys.exit(0)
BTN_LEFT, KEY_LEFTALT = 0x110, 56
alt, double = "alt" in sys.argv[3:], "double" in sys.argv[3:]
if "right" in sys.argv[3:]: BTN_LEFT = 0x111                  # BTN_RIGHT
if alt:
    send(fake, 10, u32(KEY_LEFTALT) + u32(1)); roundtrip(); time.sleep(0.1)   # keyboard_key pressed (fake_input v4)
for n in range(2 if double else 1):
    send(fake, 2, u32(BTN_LEFT) + u32(1)); roundtrip()    # button pressed
    time.sleep(0.08)
    send(fake, 2, u32(BTN_LEFT) + u32(0)); roundtrip()    # released
    if os.environ.get("FAKECLICK_STAMP"): print(f"fakeclick-release {int(time.time() * 1000)}", flush=True)   # PERF2
    if double and n == 0: time.sleep(0.12)
if alt:
    time.sleep(0.1); send(fake, 10, u32(KEY_LEFTALT) + u32(0)); roundtrip()
print(f"fakeclick: clicked {x:.0f},{y:.0f}" + (" alt" if alt else "") + (" double" if double else "") + (" right" if BTN_LEFT == 0x111 else ""))
