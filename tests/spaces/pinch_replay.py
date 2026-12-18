#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""LPAD2: libinput debug-events log -> what KWin 6.8's touchpad pinch recognizer sends the script's PinchGestureHandlers.
    pinch_replay.py LOG [--from N --to M] [--gap MS] [--json OUT.json] [--qml OUT.qml]
The recognizer is copied from kwin 6.8 src/gestures.cpp (GestureRecognizer::start/update/endPinchGesture) and
src/scripting/gesturehandler.cpp (PinchGestureHandler::setProgress emits progressChanged only when the value changes,
and keeps the last value across gestures): progress = |scale - 1| / 0.2 (NOT clamped), direction = scale < 1 ?
Contracting : Expanding, a handler whose direction no longer matches is cancelled (and a new pinch starts when none is
left), release = activated when progress >= 1, else cancelled. Handlers here: "in" (Contracting, 4 fingers) and "out"
(Expanding, 4 fingers), registered in that order, as in kwin/scripts/skeuopear-overview-gesture main.qml.
Output events [t_ms, op, dir, value, scale]: op "p" = onProgressChanged(value), "a" = onActivated, "c" = onCancelled.
--qml writes a ShortcutHandler-free QML fragment: `property var lpReplay: [...]` for the test copy's replay Timer."""
import argparse, json, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("log"); ap.add_argument("--from", dest="lo", type=int, default=1)
ap.add_argument("--to", dest="hi", type=int, default=10**9); ap.add_argument("--gap", type=float, default=0)
ap.add_argument("--json"); ap.add_argument("--qml")
a = ap.parse_args()

rx = re.compile(r"GESTURE_PINCH_(BEGIN|UPDATE|END)\s+(?:\d+\s+)?\+([\d.]+)s\s+(\d+)(.*)")
gestures, cur = [], None
for i, line in enumerate(open(a.log, errors="replace"), 1):
    if i < a.lo or i > a.hi: continue
    m = rx.search(line)
    if not m: continue
    k, t, f, rest = m.group(1), float(m.group(2)) * 1000, int(m.group(3)), m.group(4)
    if k == "BEGIN": cur = {"f": f, "ev": [(t, "B", None)]}
    elif cur is None: continue
    elif k == "UPDATE":
        s = re.search(r"\)\s+([\d.]+)\s+@", rest)
        cur["ev"].append((t, "U", float(s.group(1))))
    else:
        cur["ev"].append((t, "C" if "cancelled" in rest else "E", None)); gestures.append(cur); cur = None

S_MIN = 0.2   # PinchGesture::s_minimumScaleDelta
handlers = [{"dir": "in", "contract": True, "f": 4, "progress": 0.0}, {"dir": "out", "contract": False, "f": 4, "progress": 0.0}]
out, active, clock, last_end = [], [], 0.0, None
summary = []
for gi, g in enumerate(gestures):
    t0 = g["ev"][0][0]
    if last_end is not None:
        clock = out[-1][0] + (a.gap if a.gap else t0 - last_end)
    scale, kinds = 1.0, []
    def emit(t, op, h, v=None):
        out.append([round(clock + t - t0, 1), op, h["dir"], None if v is None else round(v, 4), round(scale, 3)])
    for t, k, s in g["ev"]:
        if k == "B":
            active = [h for h in handlers if h["f"] == g["f"]]   # startPinchGesture: direction does not matter yet
        elif k == "U":
            scale = s
            contract = s < 1
            for _ in range(2):                                    # "Eliminate wrong gestures (takes two iterations)"
                if not active: active = [h for h in handlers if h["f"] == g["f"]]
                keep = []
                for h in active:
                    if h["contract"] != contract: emit(t, "c", h)
                    else: keep.append(h)
                active = keep
            for h in active:
                p = abs(s - 1) / S_MIN
                if p != h["progress"]:
                    h["progress"] = p; emit(t, "p", h, p)
        else:   # END (or libinput cancel: KWin cancels every active one)
            for h in active:
                emit(t, "a" if k == "E" and abs(scale - 1) / S_MIN >= 1 else "c", h)
            active = []
    last_end = g["ev"][-1][0]
    ups = [e for e in g["ev"] if e[1] == "U"]
    summary.append(f"pinch {gi:2d} at {clock:7.0f} ms: {len(ups):2d} updates {g['ev'][-1][0] - t0:4.0f} ms, scale "
                   f"{min(e[2] for e in ups):.2f}..{max(e[2] for e in ups):.2f} end {ups[-1][2]:.2f}")
print("\n".join(summary), file=sys.stderr)
if a.json: json.dump(out, open(a.json, "w"))
if a.qml:
    open(a.qml, "w").write("    property var lpReplay: " + json.dumps(out) + "\n")
print(f"{len(gestures)} pinches, {len(out)} handler events, {out[-1][0] / 1000:.1f} s", file=sys.stderr)
