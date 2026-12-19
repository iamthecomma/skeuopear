#!/usr/bin/env python3
"""Type lowercase letters, digits, space, Return/Escape/Down in a NESTED test KWin through org_kde_kwin_fake_input
keyboard_key (v4); never the live desktop (SAFETY S9). Wire code copied from fakeclick.py.
    faketype.py TEXT [TEXT …]   each arg is typed; the words RET, ESC, DOWN, UP, MENU, TAB press that key"""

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
    sys.exit("faketype: no org_kde_kwin_fake_input global")
send(fake, 0, string("skeuopear-test") + string("synthetic click in a nested test KWin"))
roundtrip()

KEYS = {c: k for c, k in zip("qwertyuiop", range(16, 26))}
KEYS.update({c: k for c, k in zip("asdfghjkl", range(30, 39))})
KEYS.update({c: k for c, k in zip("zxcvbnm", range(44, 51))})
KEYS.update({c: k for c, k in zip("1234567890", range(2, 12))})
KEYS.update({" ": 57, ".": 52, "-": 12})
NAMED = {"RET": 28, "ESC": 1, "DOWN": 108, "UP": 103, "MENU": 127, "TAB": 15}


def press(code):
    send(fake, 10, u32(code) + u32(1)); roundtrip(); time.sleep(0.04)
    send(fake, 10, u32(code) + u32(0)); roundtrip(); time.sleep(0.06)


for arg in sys.argv[1:]:
    if arg in NAMED:
        press(NAMED[arg])
        continue
    for ch in arg:
        if ch in KEYS:
            press(KEYS[ch])
print("faketype: typed " + " ".join(sys.argv[1:]))
