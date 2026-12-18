#!/usr/bin/env python3
"""FILES1: synthesizes data/sounds/trash.wav, Skeuopear's own "moved to the Trash" sound (no recorded or Apple audio):
a short paper crumple (crackles of band-passed noise, denser then sparser) ending in a soft low thump. Deterministic
(seeded), stdlib only. Run from shell/delete-helper:  python3 tools/make_trash_sound.py"""
import math, random, struct, wave, pathlib

RATE, DUR = 44100, 0.42
rnd = random.Random(20261218)
n = int(RATE * DUR)
buf = [0.0] * n
# crumple: ~70 crackles, each a 2-9 ms burst of noise through a one-pole band (bright -> duller as it settles)
for k in range(70):
    t0 = 0.30 * (rnd.random() ** 1.6)            # dense at the start
    start = int(t0 * RATE); length = int(RATE * rnd.uniform(0.002, 0.009))
    amp = 0.55 * (1 - t0 / 0.34) * rnd.uniform(0.4, 1.0)
    a = rnd.uniform(0.55, 0.85) - 0.3 * t0          # low-pass coefficient
    lp = hp = 0.0
    for i in range(length):
        if start + i >= n: break
        x = rnd.uniform(-1, 1)
        lp += a * (x - lp); hp = x - lp             # band: noise minus its low part, then smoothed
        env = math.sin(math.pi * i / length)
        buf[start + i] += amp * env * (0.6 * hp + 0.4 * lp)
# thump: 85 Hz, 120 ms, at the end of the crumple
t0 = int(0.27 * RATE)
for i in range(int(0.12 * RATE)):
    if t0 + i >= n: break
    t = i / RATE
    buf[t0 + i] += 0.35 * math.sin(2 * math.pi * 85 * t) * math.exp(-t / 0.035) * min(1, t / 0.004)
peak = max(abs(v) for v in buf) or 1
fade = int(0.03 * RATE)
out = pathlib.Path(__file__).resolve().parent.parent / "data/sounds/trash.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    frames = bytearray()
    for i, v in enumerate(buf):
        g = 0.7 / peak * (min(1, (n - i) / fade))
        frames += struct.pack("<h", int(max(-1, min(1, v * g)) * 32767))
    w.writeframes(bytes(frames))
print(out, n, "samples")
