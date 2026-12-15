"""folder-desktop (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed display — a display on its stand with a window on the screen, blind-pressed into the centre of the card front.
b  Little display — a small graphite display on its stand, a blue desktop with two windows on the screen, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a display on its stand with a window on the screen in white on #1f9a8a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "desktop", "#1f9a8a"
TITLES = {"a": "Pressed display", "b": "Little display", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.display)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
