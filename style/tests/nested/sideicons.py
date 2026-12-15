#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Throwaway sidebar icon theme for the review-2 pair (DECIDED D1: Dolphin sidebar, skeuomorphic place icons vs symbols).
    sideicons.py A|C OUT_ICONS_DIR      → OUT_ICONS_DIR/SkSide{A,C}/ (inherits breeze-dark); prints the theme name
A = aluminium-theme drafts '<name>-symbolic/a.svg' (line symbols) tinted color.sidebar_icon (tokens);
C = drafts '<name>/b.svg' (kraft folder with an object; R1C2's sidebar recommendation, RUN1/R1C2-sidebar/README.md).
Drafts are NOT approved place icons yet: test pictures only, nothing here ships."""
import json, pathlib, sys
DRAFTS = pathlib.Path.home() / 'Claude/Software Projects/aluminium-theme/drafts/icons'
TOK = pathlib.Path(__file__).resolve().parents[3] / 'design' / 'tokens.json'
# name Dolphin/KIO asks for → draft folder (KF6 asks folder-downloads, drafts have folder-download)
NAMES = {'user-home': 'user-home', 'folder-documents': 'folder-documents', 'folder-downloads': 'folder-download',
         'folder-download': 'folder-download', 'folder-music': 'folder-music', 'folder-pictures': 'folder-pictures',
         'folder-videos': 'folder-videos', 'user-trash': 'user-trash', 'network-workgroup': 'network-workgroup',
         'folder-root': 'folder-root', 'drive-harddisk': 'drive-harddisk', 'user-desktop': 'folder'}
v, out = sys.argv[1], pathlib.Path(sys.argv[2])
tint = json.loads(TOK.read_text())['color']['sidebar_icon']
theme = out / f'SkSide{v}'; d = theme / 'scalable' / 'places'; d.mkdir(parents=True, exist_ok=True)
for name, src in NAMES.items():
    cands = [DRAFTS / f'{src}-symbolic' / 'a.svg', DRAFTS / src / 'a.svg'] if v == 'A' else [DRAFTS / src / 'b.svg']
    f = next((c for c in cands if c.exists()), None)
    if not f:
        continue
    s = f.read_text()
    if v == 'A':
        s = s.replace('.ColorScheme-Text{color:#dedede}', '.ColorScheme-Text{color:%s}' % tint)
    (d / f'{name}.svg').write_text(s)
(theme / 'index.theme').write_text(f'[Icon Theme]\nName=SkSide{v}\nInherits=breeze-dark\nDirectories=scalable/places\n\n'
                                   '[scalable/places]\nSize=16\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Places\n')
print(f'SkSide{v}')
