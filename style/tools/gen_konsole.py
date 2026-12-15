#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate Konsole data for Skeuopear (D2 look B) from design/tokens.json:
  style/data/konsole/SkeuopearDark.colorscheme   graphite background, Terminal.app ANSI colours (color.terminal.ansi)
  style/data/konsole/Skeuopear.profile           Ubuntu Mono (font.family_mono), margin color.terminal.pad

Usage: python3 style/tools/gen_konsole.py [--check]   (--check: exit 1 if the files are out of date)
Install: copy both into ~/.local/share/konsole/ and set DefaultProfile=Skeuopear.profile in konsolerc.
The tabs themselves are drawn by the style (document-mode Terminal tabs); this is only the terminal area.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
TOK = ROOT / 'design' / 'tokens.json'
OUT = ROOT / 'style' / 'data' / 'konsole'


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k):
    """a faded k of the way towards b (Konsole's 'faint' colours)."""
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def c(t):
    return ','.join(map(str, t))


def scheme(term):
    bg, fg = rgb(term['bg']), rgb(term['text'])
    out = []

    def entry(name, col):
        out.append(f'[{name}]\nColor={c(col)}\n')
    entry('Background', bg); entry('BackgroundFaint', bg); entry('BackgroundIntense', bg)
    for i, (n, b) in enumerate(zip(term['ansi']['normal'], term['ansi']['bright'])):
        n, b = rgb(n), rgb(b)
        entry(f'Color{i}', n); entry(f'Color{i}Faint', mix(n, bg, .4)); entry(f'Color{i}Intense', b)
    entry('Foreground', fg); entry('ForegroundFaint', mix(fg, bg, .4)); entry('ForegroundIntense', rgb(term['text_bold']))
    out.append('[General]\nBlur=false\nColorRandomization=false\nDescription=Skeuopear Dark\nOpacity=1\nWallpaper=\n')
    return '\n'.join(out)


def profile(t):
    term, mono = t['color']['terminal'], t['font']['family_mono']
    pt = 11  # Ubuntu Mono runs small: 11 pt ≈ the 10 pt of other monospace fonts (same as kdeglobals 'fixed')
    return (f'[Appearance]\nAntiAliasFonts=true\nColorScheme=SkeuopearDark\n'
            f'Font={mono},{pt},-1,5,400,0,0,0,0,0,0,0,0,0,0,1\n\n'
            f'[General]\nName=Skeuopear\nParent=FALLBACK/\nTerminalMargin={int(term["pad"])}\nTerminalCenter=false\n\n'
            f'[Scrolling]\nScrollBarPosition=1\n')


def main():
    t = json.loads(TOK.read_text())
    files = {OUT / 'SkeuopearDark.colorscheme': scheme(t['color']['terminal']), OUT / 'Skeuopear.profile': profile(t)}
    if '--check' in sys.argv:
        stale = [p.name for p, s in files.items() if not p.exists() or p.read_text() != s]
        print('stale: ' + ', '.join(stale) if stale else 'up to date'); return 1 if stale else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for p, s in files.items():
        p.write_text(s); print('wrote', p.relative_to(ROOT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
