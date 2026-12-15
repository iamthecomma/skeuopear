#!/usr/bin/env python3
"""Offscreen render of Scene.qml (R1LP). No window on the desktop: QT_QPA_PLATFORM=offscreen, software Qt Quick.

usage: render.py ASSETS OUT NAME --felt green|blue --entry cloth|dock [--speed 0.8] [--slow 1] [--fps 50]
Writes OUT/NAME.gif (800x500), OUT/NAME.webp (960x600), OUT/NAME-open.png (last open frame, 1280x800),
OUT/NAME-strip.png (8 moments of the opening), OUT/NAME.json (per-frame render ms, physics solve ms, residuals).
"""
import argparse, json, os, shutil, statistics, subprocess, sys, time
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView

ap = argparse.ArgumentParser()
ap.add_argument("assets"); ap.add_argument("out"); ap.add_argument("name")
ap.add_argument("--felt", default="green"); ap.add_argument("--entry", default="cloth")
ap.add_argument("--speed", type=float, default=0.8); ap.add_argument("--slow", type=float, default=1.0)
ap.add_argument("--fps", type=int, default=50); ap.add_argument("--no-close", action="store_true")
a = ap.parse_args()

app = QGuiApplication(sys.argv)
view = QQuickView()
view.setInitialProperties({"assets": QUrl.fromLocalFile(os.path.abspath(a.assets)), "felt": a.felt,
                           "entry": a.entry, "speed": a.speed,
                           "meta": json.load(open(os.path.join(a.assets, "chips.json")))})
view.setSource(QUrl.fromLocalFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Scene.qml")))
if view.status() != QQuickView.Ready:
    for e in view.errors(): print(e.toString())
    sys.exit(1)
view.resize(1280, 800); view.show()
root = view.rootObject()
P = lambda k: root.property(k)
print(f"solve {P('solveMs'):.0f} ms, {P('iterations')} iterations, residual {P('maxErr'):.2f} px, "
      f"rot {P('maxRot'):.3f} rad, open {P('openDuration'):.3f} s, close {P('closeDuration'):.3f} s")

fdir = os.path.join(os.path.expanduser("~/.cache/R1LP/frames"), a.name)
shutil.rmtree(fdir, ignore_errors=True); os.makedirs(fdir)
os.makedirs(a.out, exist_ok=True)
step = 1.0 / a.fps / a.slow
plan = [("open", 0.0)] * int(0.30 * a.fps)
n = int((P("openDuration") + 0.02) / step) + 1
plan += [("open", i * step) for i in range(n)]
plan += [("open", P("openDuration") + 0.05)] * int(1.2 * a.fps)
if not a.no_close:
    m = int(P("closeDuration") / step) + 1
    plan += [("close", i * step) for i in range(m)]
    plan += [("close", P("closeDuration") + 0.3)] * int(0.3 * a.fps)

times, last_open = [], None
for k, (mode, t) in enumerate(plan):
    root.setProperty("mode", mode); root.setProperty("t", t)
    t0 = time.perf_counter(); img = view.grabWindow(); times.append((time.perf_counter() - t0) * 1000)
    img.save(os.path.join(fdir, f"{k:04d}.png"))
    if mode == "open": last_open = k

shutil.copy(os.path.join(fdir, f"{last_open:04d}.png"), os.path.join(a.out, f"{a.name}-open.png"))
# filmstrip of the opening: 8 moments
from PIL import Image, ImageDraw
start = int(0.30 * a.fps); idx = [start + round(i * (n - 1) / 7) for i in range(8)]
strip = Image.new("RGB", (4 * 320, 2 * 200 + 2 * 18), (20, 20, 22)); d = ImageDraw.Draw(strip)
for j, k in enumerate(idx):
    im = Image.open(os.path.join(fdir, f"{k:04d}.png")).convert("RGB").resize((320, 200), Image.LANCZOS)
    x, y = (j % 4) * 320, (j // 4) * 218
    strip.paste(im, (x, y + 18)); d.text((x + 4, y + 3), f"{(k - start) * step * 1000:.0f} ms", fill=(230, 230, 230))
strip.save(os.path.join(a.out, f"{a.name}-strip.png"))

ff = ["heavy-run", "ffmpeg", "-loglevel", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(fdir, "%04d.png")]
subprocess.run(ff + ["-vf", "scale=800:500:flags=lanczos,split[s0][s1];[s0]palettegen=stats_mode=diff[p];"
                            "[s1][p]paletteuse=dither=sierra2_4a", "-loop", "0", os.path.join(a.out, f"{a.name}.gif")],
               check=True)
subprocess.run(ff + ["-vf", "scale=960:600:flags=lanczos", "-c:v", "libwebp", "-quality", "82", "-loop", "0",
                     os.path.join(a.out, f"{a.name}.webp")], check=True)
moving = times[int(0.30 * a.fps): int(0.30 * a.fps) + n]
stats = {"name": a.name, "felt": a.felt, "entry": a.entry, "speed": a.speed, "slow": a.slow, "fps": a.fps,
         "frames": len(plan), "solve_ms": P("solveMs"), "iterations": P("iterations"), "residual_px": P("maxErr"),
         "max_rot_rad": P("maxRot"), "open_s": P("openDuration"), "close_s": P("closeDuration"),
         "frame_ms_moving": {"median": statistics.median(moving), "p95": sorted(moving)[int(len(moving) * .95)],
                             "max": max(moving)},
         "note": "software Qt Quick (QT_QUICK_BACKEND=software), offscreen, 1280x800, on this machine; grabWindow "
                 "= scene sync + raster render + readback. Not a GPU number."}
json.dump(stats, open(os.path.join(a.out, f"{a.name}.json"), "w"), indent=1)
print(json.dumps(stats["frame_ms_moving"]), "->", a.out)
