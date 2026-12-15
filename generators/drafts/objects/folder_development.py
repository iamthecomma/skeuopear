"""folder-development (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed brackets — code brackets </>, blind-pressed into the centre of the card front.
b  Claw hammer — a claw hammer lying across the front of the folder: hickory handle with a rubber grip, a forged steel head, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, code brackets </> in white on #5a6a7a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "development", "#5a6a7a"
TITLES = {"a": "Pressed brackets", "b": "Claw hammer", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.hammer)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
