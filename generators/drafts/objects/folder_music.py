"""folder-music (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed notes — two beamed eighth notes, blind-pressed into the centre of the card front.
b  Record and sleeve — a record half out of its printed sleeve: black vinyl with a red label, the sleeve in two colours, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, two beamed eighth notes in white on #9a2a8a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "music", "#9a2a8a"
TITLES = {"a": "Pressed notes", "b": "Record and sleeve", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.record)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
