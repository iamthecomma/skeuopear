"""folder-locked (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed padlock — a shut padlock, blind-pressed into the centre of the card front.
b  Brass padlock — a brass padlock hanging shut: a steel shackle, the brass body with a keyhole plate, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a shut padlock in white on #c0302a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "locked", "#c0302a"
TITLES = {"a": "Pressed padlock", "b": "Brass padlock", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.padlock)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
