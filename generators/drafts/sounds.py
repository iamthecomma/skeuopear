"""Draft system sounds, synthesised from scratch (no samples): three timbres per theme, one short motif per event.
Skeuopear: a = glass, b = wood (marimba-like), c = air (soft pad). Cyberpear: a = blip (pulse wave),
b = phosphor (FM), c = data chirp (fast arpeggio). Output: 16-bit mono WAV, 44.1 kHz (the build converts to .oga later).
"""
from __future__ import annotations
import math, random, struct, wave

RATE = 44100
# event -> list of (semitones above A4, start s, length s); "noise:" events use filtered noise
MOTIFS = {
    "bell": [(7, 0, .5)], "bell-window-system": [(7, 0, .4)],
    "dialog-information": [(4, 0, .45)], "dialog-question": [(0, 0, .2), (7, .12, .45)],
    "dialog-warning": [(5, 0, .22), (5, .18, .4)], "dialog-error": [(7, 0, .2), (0, .14, .5)],
    "completion-success": [(0, 0, .2), (4, .1, .2), (7, .2, .5)], "complete-copy": [(9, 0, .5)],
    "complete-media-burn": [(0, 0, .25), (7, .15, .25), (12, .3, .6)], "complete-media-error": [(5, 0, .25), (-2, .18, .5)],
    "device-added": [(0, 0, .2), (12, .1, .4)], "device-removed": [(12, 0, .2), (0, .1, .4)],
    "message-new-email": [(7, 0, .18), (11, .1, .18), (14, .2, .5)], "message-new-instant": [(12, 0, .16), (16, .09, .4)],
    "message-contact-in": [(4, 0, .16), (9, .1, .4)], "message-contact-out": [(9, 0, .16), (4, .1, .4)],
    "message-sent-instant": "noise:whoosh", "audio-volume-change": [(12, 0, .09)],
    "camera-shutter": "noise:shutter", "screen-capture": "noise:shutter", "trash-empty": "noise:crumple",
}
TIMBRE = {
    ("pear", "a"): "glass", ("pear", "b"): "wood", ("pear", "c"): "air",
    ("cyber", "a"): "pulse", ("cyber", "b"): "fm", ("cyber", "c"): "chirp",
}


def _note(buf, f, t0, dur, timbre):
    n0 = int(t0 * RATE)
    n = int(dur * RATE)
    for i in range(n):
        t = i / RATE
        if timbre == "glass":
            env = min(1, t / .003) * math.exp(-t * 7)
            s = math.sin(2 * math.pi * f * t) + .45 * math.sin(2 * math.pi * f * 2.76 * t) * math.exp(-t * 14) + .2 * math.sin(2 * math.pi * f * 5.4 * t) * math.exp(-t * 25)
        elif timbre == "wood":
            env = min(1, t / .002) * math.exp(-t * 16)
            s = math.sin(2 * math.pi * f / 2 * t) + .5 * math.sin(2 * math.pi * f * 2 * t) * math.exp(-t * 30)
        elif timbre == "air":
            env = min(1, t / .06) * math.exp(-t * 4)
            s = math.sin(2 * math.pi * f * t) + .3 * math.sin(2 * math.pi * f * 1.005 * t) + .15 * math.sin(2 * math.pi * f * 2 * t)
        elif timbre == "pulse":
            env = min(1, t / .002) * math.exp(-t * 9)
            s = 1.0 if (f * t) % 1 < .25 else -1.0
            s *= .35
        elif timbre == "fm":
            env = min(1, t / .004) * math.exp(-t * 6)
            s = math.sin(2 * math.pi * f * t + 2.2 * math.exp(-t * 8) * math.sin(2 * math.pi * f * 3 * t))
        else:  # chirp: the note as a fast 3-step arpeggio
            env = min(1, t / .002) * math.exp(-t * 10)
            step = int(t / .035) % 3
            s = .4 * (1.0 if (f * (1, 1.26, 1.5)[step] * t) % 1 < .5 else -1.0)
        if n0 + i < len(buf):
            buf[n0 + i] += .32 * env * s


def _noise(buf, kind, timbre):
    rnd = random.Random(3)
    y = 0.0
    n = len(buf)
    for i in range(n):
        t = i / RATE
        if kind == "whoosh":
            a = math.sin(math.pi * min(1, t / .35)) ** 2
            k = .02 + .3 * min(1, t / .35)
        elif kind == "shutter":
            a = math.exp(-t * 60) + (math.exp(-(t - .09) * 60) if t > .09 else 0)
            k = .6
        else:  # crumple: random crackles
            a = (rnd.random() < .02) * math.exp(-t * 3) * 1.5 + .1 * math.exp(-t * 4)
            k = .5
        x = rnd.uniform(-1, 1)
        y += k * (x - y)                     # one-pole low-pass: brighter as k grows
        crush = timbre in ("pulse", "chirp")
        s = round(y * 6) / 6 if crush else y
        buf[i] += .5 * a * s


def _paper(buf, variant):
    """Paper in the hands (round 2, the user: "more real, like paper crumbling or tearing or shredding").
    Crumpling is thousands of tiny, very bright clicks bunched into squeezes; a = crumple (three squeezes),
    b = crumple then a quick tear, c = a shredder: a low motor under a dense even crackle."""
    rnd = random.Random(11)
    n = len(buf)
    dur = n / RATE
    # Pitch (round SKEUOPEAR SR, the user on b: "make its pitch lower"): `low` keeps part of each click's body (a softer
    # first difference) and darkens the low-pass, moving the crackle's energy down; a and c stay as they were (1.0).
    low = {"b": .3}.get(variant, 1.0)

    def burst(t0, amp, length, bright):
        bright *= low
        i0 = int(t0 * RATE)
        m = max(8, int(length * RATE))
        y = 0.0
        prev = 0.0
        for j in range(m):
            if i0 + j >= n:
                break
            x = rnd.uniform(-1, 1)
            hp = x - low * prev               # first difference: thin, papery, no thump (less so when low < 1)
            prev = x
            y += bright * (hp - y)
            buf[i0 + j] += amp * y * math.exp(-6 * j / m)

    squeezes = {"a": [(0.0, .26), (.32, .52), (.58, .80)], "b": [(0.0, .24), (.30, .46)], "c": []}[variant]
    for a, b in squeezes:
        t = a
        while t < b:
            env = math.sin(math.pi * (t - a) / (b - a))
            burst(t, (.15 + .85 * rnd.random() ** 3) * env, rnd.uniform(.0008, .006), rnd.uniform(.5, .95))
            t += rnd.expovariate(260 * (0.3 + env))
    if variant == "b":                        # the tear: a fast run of crackles getting brighter, then a snap
        t = .52
        while t < .80:
            k = (t - .52) / .28
            burst(t, .35 + .4 * k, .0015, .55 + .4 * k)
            t += rnd.expovariate(900)
        burst(.80, 1.0, .004, .95)
    if variant == "c":                        # shredder: motor + even crackle, starts and runs down
        for i in range(n):
            t = i / RATE
            env = min(1, t / .06) * (1 if t < dur - .15 else max(0, (dur - t) / .15))
            buf[i] += .18 * env * (math.sin(2 * math.pi * 95 * t) * .6 + math.sin(2 * math.pi * 190 * t) * .3
                                   + math.sin(2 * math.pi * 285 * t) * .1)
        t = .05
        while t < dur - .12:
            burst(t, .25 + .5 * rnd.random() ** 2, rnd.uniform(.001, .004), rnd.uniform(.6, .95))
            t += rnd.expovariate(700)


def make(theme, v, event, path):
    if theme == "pear" and event == "trash-empty":
        buf = [0.0] * int(.95 * RATE)
        _paper(buf, v)
        peak = max(1e-6, max(abs(x) for x in buf))
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
            w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x * .8 / peak)) * 32000)) for x in buf))
        return
    timbre = TIMBRE[(theme, v)]
    motif = MOTIFS[event]
    dur = .6 if isinstance(motif, str) else max(t0 + d for _s, t0, d in motif) + .1
    buf = [0.0] * int(dur * RATE)
    if isinstance(motif, str):
        _noise(buf, motif.split(":")[1], timbre)
    else:
        base = 440 * (2 ** (3 / 12)) if theme == "pear" else 440 * 2 ** (-2 / 12)
        for semis, t0, d in motif:
            _note(buf, base * 2 ** (semis / 12), t0, d, timbre)
    peak = max(1e-6, max(abs(x) for x in buf))
    g = min(1.0, .8 / peak)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x * g)) * 32000)) for x in buf))
