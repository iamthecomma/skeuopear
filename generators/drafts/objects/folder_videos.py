"""folder-videos (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed film — a strip of film with sprocket holes, blind-pressed into the centre of the card front.
b  Popcorn carton — a striped cinema popcorn carton, heaped with popped corn: the movies, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a strip of film with sprocket holes in white on #b0203a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "videos", "#b0203a"
TITLES = {"a": "Pressed film", "b": "Popcorn carton", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.popcorn)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
