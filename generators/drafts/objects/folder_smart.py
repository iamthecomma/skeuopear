"""folder-smart (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed gear — a gear wheel, blind-pressed into the centre of the card front.
b  Brass gears — two brass gear wheels meshing, the big one standing behind the small one: the folder works by its own rules, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a gear wheel in white on #6a7a8a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "smart", "#6a7a8a"
TITLES = {"a": "Pressed gear", "b": "Brass gears", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.gears)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
