"""folder-network (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed globe — a globe with meridian, equator and parallels, blind-pressed into the centre of the card front.
b  Desk globe — a desk globe: blue sea and green land on a sphere, a brass half-meridian, a turned walnut foot, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a globe with meridian, equator and parallels in white on #1a7ab0.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "network", "#1a7ab0"
TITLES = {"a": "Pressed globe", "b": "Desk globe", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.desk_globe)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
