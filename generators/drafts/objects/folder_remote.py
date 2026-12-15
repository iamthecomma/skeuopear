"""folder-remote (round AC IC1, 2026-11-25): the approved manila folder, three ways of showing what it holds (placekit.py).
a  Pressed signal — a transmitter sending two arcs of signal, blind-pressed into the centre of the card front.
b  Paper aeroplane — a paper aeroplane gliding in from far away, its folded wings in two shades of white, standing in front of the folder.
c  Enamel badge — a round brass-rimmed enamel badge on the front, a transmitter sending two arcs of signal in white on #5a3ab0.
"""
from __future__ import annotations
from . import placekit as K, placeobj as O

SYMBOL, COLOUR = "remote", "#5a3ab0"
TITLES = {"a": "Pressed signal", "b": "Paper aeroplane", "c": "Enamel badge"}


def a() -> str:
    return K.pressed(SYMBOL)


def b() -> str:
    return K.with_object(O.paper_plane)


def c() -> str:
    return K.badge(SYMBOL, COLOUR)


DESIGNS = {"a": a, "b": b, "c": c}
