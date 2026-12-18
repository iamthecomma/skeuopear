#!/usr/bin/env python3
"""PERF2 report from a perf2.sh run dir: open latency per target (trigger -> KWin windowAdded), scroll frame stats."""
import re, statistics as st, sys, os
d = sys.argv[1]
steps = open(os.path.join(d, "steps.log"), errors="replace").read().splitlines()
kw = [l for l in open(os.path.join(d, "kwin.log"), errors="replace") if "PERF2-ADD" in l]
adds = []
for l in kw:
    m = re.search(r"PERF2-ADD (\d+) (.*)", l)
    if m: adds.append((int(m.group(1)), m.group(2)))
lat = {}
for l in steps:
    m = re.match(r"PERF2-TRIG (\d+) (\S+) (\d+)", l)
    if not m: continue
    t, name, n = int(m.group(1)), m.group(2), int(m.group(3))
    a = next((x for x in adds if t <= x[0] <= t + 1500), None)
    lat.setdefault(name, []).append(a[0] - t if a else None)
print("open latency ms (trigger -> popup window mapped), n each; first = cold")
for k, v in lat.items():
    ok = [x for x in v if x is not None]; warm = [x for x in v[1:] if x is not None]
    print(f"  {k:20s} cold {v[0]}  warm median {st.median(warm) if warm else '-'}  min {min(warm) if warm else '-'}  max {max(warm) if warm else '-'}  miss {v.count(None)}/{len(v)}")
def ms(s):
    h, m, x = s.split(":"); return (int(h) * 3600 + int(m) * 60 + float(x)) * 1000
frames = []   # (t ms, frame ms, render ms, window)
for l in open(os.path.join(d, "plasma.log"), errors="replace"):
    m = re.match(r"(\d\d:\d\d:\d\d\.\d\d\d) qt.scenegraph.time.renderloop \[window (\w+)\].*frame rendered in (\d+)ms, sync=(\d+), render=(\d+), swap=(\d+)", l)
    if m: frames.append((ms(m.group(1)), int(m.group(3)), int(m.group(5)), m.group(2)))
print(f"render-loop frame lines: {len(frames)}")
spans = {}
for l in steps:
    m = re.match(r"SCROLL-(\w)-(\d)-(\w+) fakescroll-(start|end) (\S+)", l)
    if m: spans.setdefault((m.group(1), m.group(2), m.group(3)), {})[m.group(4)] = ms(m.group(5))
for q in sorted({k[0] for k in spans}):
    iv, tot, drop, cnt, rend = [], 0, 0, 0, []
    for k, s in spans.items():
        if k[0] != q or "end" not in s: continue
        fr = [f for f in frames if s["start"] <= f[0] <= s["end"] + 300]
        if fr:   # the scrolled window = the one with most frames in the span
            w = max({f[3] for f in fr}, key=lambda x: sum(1 for f in fr if f[3] == x)); fr = [f for f in fr if f[3] == w]
        cnt += len(fr); tot += (s["end"] + 300 - s["start"])
        ts = [f[0] for f in fr]; gaps = [b - a for a, b in zip(ts, ts[1:])]
        iv += gaps; drop += sum(1 for g in gaps if g > 25); rend += [f[1] for f in fr]
    if iv:
        iv.sort(); p95 = iv[int(len(iv) * .95)]
        print(f"  scroll search '{q}': {len(spans)//2 if False else ''}{cnt} frames in {tot/1000:.1f} s = {cnt/(tot/1000):.1f} fps; "
              f"frame interval median {st.median(iv):.1f} p95 {p95:.1f} max {max(iv):.0f} ms; gaps >25 ms {drop}; frame cpu ms median {st.median(rend)} max {max(rend)}")

cost = {}
for l in steps:
    m = re.match(r"PERF2-COST (\S+)-(start|end) (\d+) (\d+) gpu_ns=(\d+) cpu_ticks=(\d+) (\d+) gpu_ns=(\d+) cpu_ticks=(\d+)", l)
    if m: cost.setdefault(m.group(1), {})[m.group(2)] = [int(m.group(i)) for i in (3, 5, 6, 8, 9)]
for k, v in cost.items():
    if "start" in v and "end" in v:
        a, b = v["start"], v["end"]; secs = (b[0] - a[0]) / 1000
        print(f"  cost {k:10s} {secs:5.1f} s: kwin GPU {(b[1]-a[1])/1e6:7.1f} ms ({(b[1]-a[1])/1e7/secs:4.1f} % busy) CPU {(b[2]-a[2])*10} ms; "
              f"plasmashell GPU {(b[3]-a[3])/1e6:7.1f} ms CPU {(b[4]-a[4])*10} ms")
# PERF3: restart mode (bar loaded at startup), preload policy, plasmashell RSS (kB), libplasma preload log lines
for l in steps:
    if l.startswith(("PERF3-START", "PERF3-BAR-MAPPED", "PERF3-RSS", "PERF3-RC")): print("  " + l)
pre = [l.strip() for l in open(os.path.join(d, "plasma.log"), errors="replace") if "preload" in l.lower() or "with a weight" in l]
print(f"  libplasma preload log lines: {len(pre)}"); [print("    " + l[:150]) for l in pre[:20]]
