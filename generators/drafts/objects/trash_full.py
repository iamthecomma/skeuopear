"""Trash, full (user-trash-full): the three bins of trash.py, full (round Answers XI1, 2026-11-25).
a  Wire-mesh basket, full — crumpled paper heaped over the chrome rim, more of it behind the mesh.
b  Rattan basket, full — crumpled paper heaped over the bound rim.
   (round 2, SKEUOPEAR SR2, 2026-12-01: a varied heap — sugar canes, plastic cups, paper, cap, wrapper — filling the opening)
c  Walnut wastebasket, full — crumpled paper heaped in the open box, over the lip.
"""
from __future__ import annotations
from . import trash

TITLES = {"a": "Wire-mesh basket, full", "b": "Rattan basket, full", "c": "Walnut wastebasket, full"}


def a() -> str:
    return trash.mesh(True)


def b() -> str:
    return trash.rattan(True)


def c() -> str:
    return trash.walnut(True)


DESIGNS = {"a": a, "b": b, "c": c}
