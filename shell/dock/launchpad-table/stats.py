#!/usr/bin/env python3
"""Measure what the physics did (R1LP): per stone, the slide after the cloth stops (ride) or the throw (dock).
usage: stats.py ASSETS --entry cloth|dock   (prints JSON; design time and real time at speed 0.8)"""
import argparse, json, math, os, statistics, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen"); os.environ.setdefault("QT_QUICK_BACKEND", "software")
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView

ap = argparse.ArgumentParser(); ap.add_argument("assets"); ap.add_argument("--entry", default="cloth"); ap.add_argument("--near-first", action="store_true"); a = ap.parse_args()
app = QGuiApplication(sys.argv); v = QQuickView()
v.setInitialProperties({"assets": QUrl.fromLocalFile(os.path.abspath(a.assets)), "entry": a.entry, "nearFirst": a.near_first,
                        "meta": json.load(open(os.path.join(a.assets, "chips.json")))})
v.setSource(QUrl.fromLocalFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Scene.qml")))
r = v.rootObject()
from PySide6.QtCore import QMetaObject, Q_RETURN_ARG
J = json.loads(QMetaObject.invokeMethod(r, "statsJson", Q_RETURN_ARG("QVariant")))
tr, rest, cyv = J["tracks"], J["rest"], J["clothY"]; cend = r.property("clothEnd")
SAMPLE, spd = 1 / 400, r.property("speed")
out = {"entry": a.entry, "cloth_end_design_s": cend, "solve_ms": r.property("solveMs"),
       "iterations": r.property("iterations"), "residual_px": r.property("maxErr"), "collisions": J["hits"]}
dist, dur, rot, peak = [], [], [], []
for t, rs in zip(tr, rest):
    xs, ys, th = t[0::3], t[1::3], t[2::3]
    if a.entry == "cloth":
        k = int(cend / SAMPLE)
        dist.append(math.hypot(xs[-1] - xs[k], ys[-1] - ys[k])); dur.append(rs - cend)
        rot.append(abs(th[-1] - th[k]) * 180 / math.pi)
        peak.append(max((cyv[i] - cyv[0]) - (ys[i] - ys[0]) for i in range(min(k, len(cyv)))))
    else:
        moved = [i for i in range(1, len(xs)) if xs[i] != xs[i - 1] or ys[i] != ys[i - 1]]
        k0 = moved[0] - 1
        dist.append(sum(math.hypot(xs[i] - xs[i - 1], ys[i] - ys[i - 1]) for i in range(k0 + 1, len(xs))))
        dur.append(rs - k0 * SAMPLE); rot.append(abs(th[-1] - th[k0]) * 180 / math.pi)
        peak.append(max(math.hypot(xs[i] - xs[i - 1], ys[i] - ys[i - 1]) / SAMPLE for i in range(k0 + 1, len(xs))))
f = lambda xs: {"min": round(min(xs), 1), "median": round(statistics.median(xs), 1), "max": round(max(xs), 1)}
out["slide_px"] = f(dist); out["slide_ms_real"] = f([d * 1000 * spd for d in dur]); out["turn_deg"] = f(rot)
if peak: out["lag_px_at_start" if a.entry == "cloth" else "peak_speed_px_s_design"] = f(peak)
print(json.dumps(out, indent=1))
