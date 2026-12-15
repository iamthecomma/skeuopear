"""folder-publicshare (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed people — two people side by side, blind-pressed into the centre of the card front.
b  Megaphone — a red-and-white megaphone held up and pointing out to the left: everyone can hear it, the folder is public, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, two people side by side in white on #18a0b8.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "publicshare", "#18a0b8"
TITLES = {"a": "Pressed people", "b": "Megaphone", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.megaphone)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
