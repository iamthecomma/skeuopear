#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Rule G (R1L2, status/RUN1/R1L2.md §1) for TOOLBAR icons: measure the toolbar symbols, print T.

    python3 style/tools/toolbar_optical.py [--theme /usr/share/icons/breeze-dark]

Same rule as the Dock: s = T / sqrt( sqrt(w*h) * sqrt(solid) ), longest visible side capped at 0.90 of the box,
never past the box, clamp 0.75..1.40, recentred on the visible box. w, h = visible bbox (alpha > 96), solid = silhouette with
holes filled after closing gaps < 6 % of the box. T = the MEDIAN size of the common toolbar set, so the median symbol keeps
today's size (R1L2: "the port picks T so the median icon keeps today's size"). The style (skeuopearopticalsize.cpp) does the same
measurement at run time; this script is where its T comes from. Measured at 4x the 22 px toolbar size (88 px)."""
import math, statistics, sys
from collections import deque
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

SET = ('go-previous go-next go-up go-home view-refresh edit-find application-menu view-list-details view-list-icons '
       'edit-copy edit-paste edit-cut edit-delete edit-undo edit-redo document-new document-open document-save '
       'document-print folder-new list-add bookmark-new configure zoom-in zoom-out tab-new view-preview view-filter '
       'edit-rename view-split-left-right document-properties system-search help-contents view-sort edit-select-all').split()
N, ALPHA, CLOSE = 88, 96, 0.06


def render(path):
    """alpha > ALPHA as a set of (y, x)"""
    img = QImage(N, N, QImage.Format_ARGB32); img.fill(0)
    p = QPainter(img); QSvgRenderer(path).render(p); p.end()
    return {(y, x) for y in range(N) for x in range(N) if (img.pixel(x, y) >> 24) > ALPHA}


def fill_holes(m, n):
    """m plus every pixel not reachable from the border of an n×n canvas through pixels outside m (4-connected)."""
    out = set(); q = deque()
    for i in range(n):
        for yx in ((i, 0), (i, n - 1), (0, i), (n - 1, i)):
            if yx not in m and yx not in out: out.add(yx); q.append(yx)
    while q:
        y, x = q.popleft()
        for yx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= yx[0] < n and 0 <= yx[1] < n and yx not in m and yx not in out:
                out.add(yx); q.append(yx)
    return {(y, x) for y in range(n) for x in range(n)} - out


def closing(m, r):
    offs = [(dy, dx) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dy * dy + dx * dx <= r * r]
    grown = {(y + dy, x + dx) for y, x in m for dy, dx in offs}
    return {p for p in grown if all((p[0] + dy, p[1] + dx) in grown for dy, dx in offs)}


def footprint(ink):
    ys = [p[0] for p in ink]; xs = [p[1] for p in ink]
    w, h = (max(xs) + 1 - min(xs)) / N, (max(ys) + 1 - min(ys)) / N
    sil = fill_holes(ink, N)
    r = max(1, round(CLOSE * N)); o = r + 1          # padded canvas so closing never glues the shape to the edge
    pad = {(y + o, x + o) for y, x in sil}
    solid = {(y - o, x - o) for y, x in fill_holes(closing(pad, r), N + 2 * o)} | sil
    solid = {p for p in solid if 0 <= p[0] < N and 0 <= p[1] < N}
    return w, h, len(solid) / (N * N)


def size_g(w, h, solid):
    return math.sqrt(math.sqrt(w * h)) * math.sqrt(math.sqrt(solid))


def main():
    theme = sys.argv[sys.argv.index('--theme') + 1] if '--theme' in sys.argv else '/usr/share/icons/breeze-dark'
    app = QGuiApplication(sys.argv[:1])
    rows = []
    for n in SET:
        a = render(f'{theme}/actions/22/{n}.svg')
        w, h, sol = footprint(a); rows.append((n, w, h, sol, size_g(w, h, sol)))
    T = statistics.median(r[4] for r in rows)
    for n, w, h, sol, sz in rows:
        s = min(T / sz, 0.90 / max(w, h), 1.0 / max(w, h)); s = min(max(s, 0.75), 1.40)
        print(f'{n:24s} w {w:.2f} h {h:.2f} solid {sol:.2f}  scale {s:.2f}')
    print(f'T = {T:.4f}  (median of {len(rows)} toolbar symbols, {theme})')


if __name__ == '__main__':
    main()
