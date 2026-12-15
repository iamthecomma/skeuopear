#!/usr/bin/env python3
"""R1J: synthetic input for the NESTED KWin only (org_kde_kwin_fake_input on $WAYLAND_DISPLAY; never the live desktop).
    input.py move X Y [X Y ...]       absolute pointer moves (50 ms apart)
    input.py drag X0 Y0 X1 Y1 [STEPS] [HOLDKEY]  left-press at X0,Y0, glide to X1,Y1, release (HOLDKEY e.g. 42=LShift held)
    input.py press X Y | release      left button
    input.py key CODE [CODE ...]      chord: press all evdev codes in order, release in reverse (125=Meta 42=Shift 29=Ctrl 56=Alt
                                      105 Left 106 Right 103 Up 108 Down 20=T)
Adapted from R1D pointer.py (wire protocol by hand, no pywayland)."""
import os, socket, struct, sys, time

sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))
nid = [2]; BUF = [b""]
def send(obj, op, payload=b""): sock.sendall(struct.pack("<IHH", obj, op, 8 + len(payload)) + payload)
def u32(v): return struct.pack("<I", v)
def fixed(v): return struct.pack("<i", int(round(v * 256)))
def string(s):
    b = s.encode() + b"\0"; return u32(len(b)) + b + b"\0" * ((4 - len(b) % 4) % 4)
def new_id():
    i = nid[0]; nid[0] += 1; return i
def roundtrip():
    cb = new_id(); send(1, 0, u32(cb)); ev = []
    while True:
        while len(BUF[0]) >= 8:
            obj, op, size = struct.unpack("<IHH", BUF[0][:8])
            if len(BUF[0]) < size: break
            ev.append((obj, op, BUF[0][8:size])); BUF[0] = BUF[0][size:]
            if obj == cb: return ev
        BUF[0] += sock.recv(65536)
reg = new_id(); send(1, 1, u32(reg)); fake = None
for obj, op, data in roundtrip():
    if obj == reg and op == 0:
        name = struct.unpack("<I", data[:4])[0]; ln = struct.unpack("<I", data[4:8])[0]
        iface = data[8:8 + ln - 1].decode(); ver = struct.unpack("<I", data[8 + ((ln + 3) // 4) * 4:][:4])[0]
        if iface == "org_kde_kwin_fake_input":
            fake = new_id(); send(reg, 0, u32(name) + string(iface) + u32(min(ver, 5)) + u32(fake))
if not fake: sys.exit("input: no fake_input")
send(fake, 0, string("r1j-tiler-test") + string("nested test KWin")); roundtrip()
BTN = 0x110
def move(x, y): send(fake, 9, fixed(x) + fixed(y)); roundtrip()
def button(state): send(fake, 2, u32(BTN) + u32(state)); roundtrip()
def key(code, state): send(fake, 10, u32(code) + u32(state)); roundtrip()
a = sys.argv[1:]; cmd = a[0]; n = list(map(float, a[1:]))
if cmd == "move":
    for i in range(0, len(n), 2): move(n[i], n[i + 1]); time.sleep(0.05)
elif cmd == "press": move(n[0], n[1]); time.sleep(0.05); button(1)
elif cmd == "release": button(0)
elif cmd == "drag":
    x0, y0, x1, y1 = n[:4]; steps = int(n[4]) if len(n) > 4 else 20; hold = int(n[5]) if len(n) > 5 else 0
    move(x0, y0); time.sleep(0.1); button(1); time.sleep(0.15)
    if hold: key(hold, 1)
    for i in range(1, steps + 1):
        move(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); time.sleep(0.03)
    time.sleep(0.3)
    if os.environ.get("DRAG_SHOT"): os.system(os.environ["DRAG_SHOT"])
    button(0)
    if hold: key(hold, 0)
elif cmd == "key":
    codes = [int(v) for v in n]
    for c in codes: key(c, 1); time.sleep(0.02)
    for c in reversed(codes): key(c, 0); time.sleep(0.02)
print("input:", cmd, "ok")
