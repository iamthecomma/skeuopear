"""folder-templates (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed set square — a drafting set square, blind-pressed into the centre of the card front.
b  Cookie cutter — a tin gingerbread-man cookie cutter standing on its edge: one shape, cut again and again — a template, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a drafting set square in white on #7a8a2a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "templates", "#7a8a2a"
TITLES = {"a": "Pressed set square", "b": "Cookie cutter", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.cookie_cutter)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
