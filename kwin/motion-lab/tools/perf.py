#!/usr/bin/env python3
"""Frame times per part from KWIN_LOG_PERFORMANCE_DATA csv + marks.txt (run on the SAME boot as the nested run:
perf timestamps are CLOCK_MONOTONIC ns, marks are wall-clock; offset = time.time() - time.monotonic() now).
    perf.py RUNDIR            (finds RUNDIR/**/kwin perf statistics*.csv and RUNDIR/**/marks.txt)"""
import csv, glob, os, statistics as st, sys, time

run = sys.argv[1]
csvs = glob.glob(f"{run}/**/kwin perf statistics*.csv", recursive=True)
off = float(sys.argv[2]) if len(sys.argv) > 2 else time.time() - time.monotonic()  # 2nd arg: offset of an older boot
#   (journalctl -b -1 -n1 -o json: __REALTIME_TIMESTAMP - __MONOTONIC_TIMESTAMP, in s)
rows = []
for c in csvs:
    with open(c) as fh:
        for r in csv.reader(fh):
            try:
                rows.append([int(x) for x in r[:6]])
            except ValueError:
                continue
rows.sort(key=lambda r: r[1])
marks = []
for m in glob.glob(f"{run}/**/marks.txt", recursive=True):
    for line in open(m):
        t, name = line.split(" ", 1)
        marks.append((float(t) - off, os.path.relpath(os.path.dirname(m), run) + ":" + name.strip()))
marks.sort()
print(f"{len(rows)} frames in {len(csvs)} csv; {len(marks)} marks")


def stats(rs, label):
    if len(rs) < 2:
        print(f"{label:28s} {len(rs)} frames"); return
    render = [(r[3] - r[2]) / 1e6 for r in rs]
    gaps = [(b[1] - a[1]) / 1e6 for a, b in zip(rs, rs[1:])]
    late = sum(1 for r in rs if r[1] - r[0] > r[5] / 2)
    q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))]
    print(f"{label:28s} {len(rs):4d} fr  render med {st.median(render):5.2f} p95 {q(render, .95):5.2f} max {max(render):6.2f} ms"
          f" | flip gap med {st.median(gaps):5.1f} p95 {q(gaps, .95):5.1f} max {max(gaps):6.1f} ms | late {late}"
          f" | refresh {rs[0][5] / 1e6:.2f} ms")


stats(rows, "ALL")
for (t0, a), (t1, _b) in zip(marks, marks[1:]):
    seg = [r for r in rows if t0 * 1e9 <= r[1] < t1 * 1e9]
    if seg:
        stats(seg, a[:28])
