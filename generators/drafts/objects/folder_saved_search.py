"""folder-saved-search (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed magnifier — a magnifying glass, blind-pressed into the centre of the card front.
b  Magnifier — a reading magnifier lying across the folder: brass rim, glass catching the light, a turned walnut handle, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a magnifying glass in white on #7a4ac0.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "saved-search", "#7a4ac0"
TITLES = {"a": "Pressed magnifier", "b": "Magnifier", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.magnifier)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
