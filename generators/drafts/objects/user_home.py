"""user-home (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed house — a house with chimney, windows and door, blind-pressed into the centre of the card front.
b  House model — a little painted wooden house: cream gable wall, red roof, a green door and a lit window, a brick chimney, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a house with chimney, windows and door in white on #c8502a.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "user-home", "#c8502a"
TITLES = {"a": "Pressed house", "b": "House model", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.house_model)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
