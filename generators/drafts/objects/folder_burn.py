"""folder-burn (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed trefoil — the radiation trefoil (Mountain Lion's burn folder), blind-pressed into the centre of the card front.
b  Gold disc — a gold recordable disc standing on its edge against the folder, a red flame printed on its label side, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, the radiation trefoil (Mountain Lion's burn folder) in white on #e08a1a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "burn", "#e08a1a"
TITLES = {"a": "Pressed trefoil", "b": "Gold disc", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.cdr)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
