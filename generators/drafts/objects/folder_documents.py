"""folder-documents (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed page — a page with a turned-down corner and lines of type, blind-pressed into the centre of the card front.
b  Fountain pen — a black fountain pen with a gold clip and band lying across the front, its steel nib pointing down-left, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a page with a turned-down corner and lines of type in white on #3a4a9a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "documents", "#3a4a9a"
TITLES = {"a": "Pressed page", "b": "Fountain pen", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.fountain_pen)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
