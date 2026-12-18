#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""MC2: MADE-UP slow/fast gestures for the video-scrub rule (common/skeuopear_flick.h), one replay file per case in DIR.
    scrub_cases.py DIR      -> DIR/<case>.replay + DIR/cases.txt ("case expected-result what")
Updates every 8 ms (his libinput cadence). Swipes: KWin units, 200 = one whole gesture. Pinches: PU DX = scale (absolute).
Not his data: shapes chosen to sit on each side of the rule (fast >= 1.5 lengths/s over the last 80 ms, slow = position)."""
import sys, os
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
cases = []

def swipe(name, expect, what, fingers, axis, sign, path, rest=150):
    """path: list of (progress, ms) legs from the current progress; axis x|y; sign -1 = up/left fingers"""
    ev, t, p = ["0 SB %d 0 0" % fingers], 0.0, 0.0
    for target, ms in path:
        n = max(1, round(ms / 8))
        step = (target - p) / n
        for _ in range(n):
            t += 8; p += step
            d = step * 200 * sign
            ev.append("%.1f SU %d %.3f %.3f" % (t, fingers, d if axis == "x" else 0, d if axis == "y" else 0))
    ev.append("%.1f SE %d 0 0" % (t + rest, fingers))
    open(f"{D}/{name}.replay", "w").write("\n".join(ev) + "\n"); cases.append(f"{name} {expect} {what}")

def pinch(name, expect, what, path, rest=150):
    ev, t, s = ["0 PB 4 0 0"], 0.0, 1.0
    for target, ms in path:
        n = max(1, round(ms / 8)); step = (target - s) / n
        for _ in range(n):
            t += 8; s += step; ev.append("%.1f PU 4 %.4f 0" % (t, s))
    ev.append("%.1f PE 4 0 0" % (t + rest))
    open(f"{D}/{name}.replay", "w").write("\n".join(ev) + "\n"); cases.append(f"{name} {expect} {what}")

U, Dn = -1, 1
# Mission Control (3 fingers up = open, down = close); expected Overview state after the case
swipe("mcA", "open", "slow-scrub-up-0.6-back-0.2-up-0.7-rest", 3, "y", U, [(0.6, 1200), (0.2, 800), (0.7, 800)])
swipe("mcB", "open", "slow-down-0.3-rest(springs-back)", 3, "y", Dn, [(0.3, 700)])
swipe("mcC", "closed", "fast-down-flick-0.15-in-60ms", 3, "y", Dn, [(0.15, 60)], rest=0)
swipe("mcD", "open", "fast-up-flick-0.12-in-50ms", 3, "y", U, [(0.12, 50)], rest=0)
swipe("mcE", "open", "slow-down-0.8-then-fast-back-to-0.6", 3, "y", Dn, [(0.8, 1000), (0.6, 60)], rest=0)
swipe("mcF", "open", "slow-down-0.4-rest", 3, "y", Dn, [(0.4, 900)])
swipe("mcG", "closed", "slow-down-0.7-rest", 3, "y", Dn, [(0.7, 1100)])
swipe("mcH", "closed", "slow-up-0.3-rest", 3, "y", U, [(0.3, 800)])
# Desktop swipe, 3 desktops in one row, starting on 1 (fingers left = toward the desktop on the right)
swipe("sw1", "1", "slow-left-0.2-rest(stay)", 3, "x", U, [(0.2, 600)])
swipe("sw2", "2", "fast-left-flick-0.15-in-50ms(KWin-alone-stays)", 3, "x", U, [(0.15, 50)], rest=0)
swipe("sw3", "2", "slow-left-0.5-then-fast-back-to-0.3-in-50ms(KWin-alone-switches)", 3, "x", U, [(0.5, 1000), (0.3, 50)], rest=0)
swipe("sw4", "3", "slow-left-0.35-rest(switch)", 3, "x", U, [(0.35, 900)])
swipe("sw5", "2", "from-desktop-1-slow-left-scrub-0.6-back-0.1-to-0.5-rest", 3, "x", U, [(0.6, 1000), (0.1, 800), (0.5, 700)])
# Launchpad pinch (4 fingers, contracting = open); expected call on release
pinch("pnA", "Cancel", "slow-in-to-0.8-rest(shown-0.4)", [(0.8, 600)])
pinch("pnB", "Commit", "fast-in-to-0.85-in-70ms", [(0.85, 70)], rest=0)
pinch("pnC", "Commit", "slow-in-0.55-out-0.75-in-0.6-rest(shown-0.8)", [(0.55, 800), (0.75, 600), (0.6, 600)])
pinch("pnD", "Cancel", "slow-in-0.55-then-fast-out-to-0.8", [(0.55, 800), (0.8, 60)], rest=0)
open(f"{D}/cases.txt", "w").write("\n".join(cases) + "\n")
print("\n".join(cases))
