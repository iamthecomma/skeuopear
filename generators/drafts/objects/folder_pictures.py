"""folder-pictures (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed camera — a camera with its lens and flash, blind-pressed into the centre of the card front.
b  Picture frame — a walnut picture frame standing on its strut: a print of hills under a sun, a cream mat around it, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a camera with its lens and flash in white on #e0602a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "pictures", "#e0602a"
TITLES = {"a": "Pressed camera", "b": "Picture frame", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.photo_frame)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
