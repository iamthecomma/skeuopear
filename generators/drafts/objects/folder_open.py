"""Folder open: the same three folders as folder.py, opened — the front leans towards the viewer and the papers fan out.
a  Manila file folder, opened — the front card tips forward, the papers lean apart.
b  Hanging file, opened — the front rod swings forward, the pressboard spreads into a wide V.
c  Bookcloth portfolio, opened — the ribbon is untied and hangs over the edge, the front board tips down onto the lining.
"""
from __future__ import annotations
from . import folder

TITLES = dict(folder.TITLES)
DESIGNS = {k: (lambda fn=fn: fn(True)) for k, fn in folder.DESIGNS.items()}
