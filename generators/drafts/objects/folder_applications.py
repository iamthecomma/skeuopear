"""folder-applications (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed A — a capital A whose crossbar is a notched ruler, blind-pressed into the centre of the card front.
b  Alphabet block — a painted wooden alphabet block: a cube seen from above-left, a raised red A on its front face, B and a star on the side, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a capital A whose crossbar is a notched ruler in white on #2f6fd0.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "applications", "#2f6fd0"
TITLES = {"a": "Pressed A", "b": "Alphabet block", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.letter_block)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
