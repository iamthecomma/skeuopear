#!/usr/bin/env python3
"""Green-screen Konsole proposals (R2B, review 2 R2-4): the inner screen tinted like the Konsole icon's small tube
(aluminium-theme drafts/icons/terminal/b.svg: #15422a -> #0b2a1a -> #03100a), but readable and with coloured text that
stays legible (ls --color, git diff, htop). Every earlier green (#7dfca5 neon on #0b2a1a) was rejected, so the text here is
near-neutral or a soft green and each ANSI colour is lifted until it reaches a contrast target on the screen colour.

  python3 style/tools/gen_konsole_green.py OUTDIR        -> OUTDIR/<Name>.colorscheme + .profile + contrast.json
  python3 style/tools/gen_konsole_green.py --ship [--check]  -> style/data/konsole/: the one the user picked (R3-1,
      2026-12-17: B Musgo) as the optional profile "Skeuopear Musgo" (SkeuopearMusgo.colorscheme, "Skeuopear Musgo.profile",
      SkeuopearMusgo.contrast.json). Since 2026-12-18 (his Live comment c261218043013a855, STYLE1) Musgo is the DefaultProfile (konsolerc), graphite optional; the Musgo profile keeps the
      default's font, margin and scroll bar, so switching profile only changes the colours. --check: exit 1 when stale.
Targets (WCAG 2 contrast ratio on the background): text and the six colours >= 4.5, their bright forms >= 6,
bright black (comments, autosuggestions) >= 3.5. Black (Color0) is the text colour htop puts on coloured bars, so every
colour is also checked as a background under Color0 (>= 4.5).
"""
import colorsys, json, pathlib, sys

T_NORMAL, T_BRIGHT, T_DIM = 4.5, 6.0, 3.5


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = map(ch, c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def lighter(c, dl):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    return tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, min(0.97, l + dl), s))


def lift(c, bg, target):
    """raise lightness (keeping hue and most of the saturation) until contrast(c, bg) >= target"""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    for _ in range(200):
        rgb = tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, l, s))
        if contrast(rgb, bg) >= target or l >= 0.97:
            return rgb
        l = min(0.97, l + 0.005)
    return rgb


# hue seeds: pastel, so that they read on green without glowing; lifted per background below
SEEDS = dict(red='#e8776b', green='#7fcf7a', yellow='#e3c766', blue='#7aa6f0', magenta='#d68fe0', cyan='#6fd0c6')
ORDER = ['red', 'green', 'yellow', 'blue', 'magenta', 'cyan']

PROPOSALS = {
    # name: (description, background, foreground, black, white, bright black)
    'SkeuoTubo': ('Skeuopear Tubo - the icon tube green, soft white text', '#0f2b1f', '#e2ece1', '#06140d', '#c9d6c8', '#7d998a'),
    'SkeuoMusgo': ('Skeuopear Musgo - darker grey-green, calm', '#152119', '#dbe5d8', '#0a120d', '#c4cfc2', '#7c8f82'),
    'SkeuoVidro': ('Skeuopear Vidro - lighter green glass', '#21402f', '#f1f5ee', '#0c1d14', '#d7e2d5', '#8fae9c'),
    'SkeuoFosforoSuave': ('Skeuopear Fosforo suave - green text kept, but soft', '#0f2b1f', '#b4e6c2', '#06140d', '#cfe3d3', '#7d998a'),
}


def build(name, spec):
    desc, bg, fg, black, white, bblack = spec
    BG = hexrgb(bg)
    normal = {k: lift(hexrgb(SEEDS[k]), BG, T_NORMAL) for k in ORDER}
    bright = {k: lift(lighter(normal[k], 0.08), BG, T_BRIGHT) for k in ORDER}  # always a visible step up
    ansi = [hexrgb(black)] + [normal[k] for k in ORDER] + [lift(hexrgb(white), BG, T_NORMAL)]
    ansii = [lift(hexrgb(bblack), BG, T_DIM)] + [bright[k] for k in ORDER] + [lift(hexrgb(fg), BG, 9)]
    FG = lift(hexrgb(fg), BG, 9.0)
    report = {'background': bg, 'text': round(contrast(FG, BG), 2), 'bright_black': round(contrast(ansii[0], BG), 2)}
    for i, k in enumerate(ORDER, 1):
        report[k] = round(contrast(ansi[i], BG), 2)
        report[k + '_bright'] = round(contrast(ansii[i], BG), 2)
        report[k + '_as_bar_under_black'] = round(contrast(hexrgb(black), ansi[i]), 2)
    report['white'] = round(contrast(ansi[7], BG), 2)
    report['red_vs_green_lightness_gap'] = round(abs(lum(ansi[1]) - lum(ansi[2])), 3)
    fails = [k for k, v in report.items() if isinstance(v, float) and not k.endswith('gap') and v < (
        T_DIM if k == 'bright_black' else T_BRIGHT if k.endswith('_bright') else T_NORMAL)]
    report['fails'] = fails
    report['_fg'], report['_bg'] = ','.join(map(str, FG)), ','.join(map(str, BG))

    def c(t):
        return ','.join(map(str, t))
    L = [f"[General]\nDescription={desc}\nOpacity=1\nBlur=false\nColorRandomization=false\n",
         f"[Background]\nColor={c(BG)}\n[BackgroundIntense]\nColor={c(BG)}\n[BackgroundFaint]\nColor={c(BG)}\n",
         f"[Foreground]\nColor={c(FG)}\n[ForegroundIntense]\nColor={c(lift(FG, BG, 12))}\n[ForegroundFaint]\nColor={c(ansii[0])}\n"]
    for i in range(8):
        L.append(f"[Color{i}]\nColor={c(ansi[i])}\n[Color{i}Intense]\nColor={c(ansii[i])}\n[Color{i}Faint]\nColor={c(ansi[i])}\n")
    prof = f"""[Appearance]
ColorScheme={name}
Font=Ubuntu Mono,13,-1,5,400,0,0,0,0,0,0,0,0,0,0,1
UseCustomCursorColor=true
CustomCursorColor={c(FG)}
CustomCursorTextColor={c(BG)}

[Cursor Options]
CursorShape=0

[General]
Name={name}
Parent=FALLBACK/
TerminalMargin=10

[Scrolling]
ScrollBarPosition=2
"""
    return '\n'.join(L), prof, report


SHIP = ('SkeuoMusgo', 'SkeuopearMusgo', 'Skeuopear Musgo')  # proposal, colorscheme file stem, profile name (+ file name)


def ship(check):
    out = pathlib.Path(__file__).resolve().parents[1] / 'data' / 'konsole'
    src, stem, human = SHIP
    desc, *rest = PROPOSALS[src]
    scheme, _, rep = build(stem, (human, *rest))
    fg, bg = rep['_fg'], rep['_bg']
    rep = {k: v for k, v in rep.items() if not k.startswith('_')}
    prof = f"""[Appearance]
AntiAliasFonts=true
ColorScheme={stem}
CustomCursorColor={fg}
CustomCursorTextColor={bg}
Font=Ubuntu Mono,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1
UseCustomCursorColor=true

[General]
Name={human}
Parent=FALLBACK/
TerminalCenter=false
TerminalMargin=10

[Scrolling]
ScrollBarPosition=1
"""
    rep = {'proposal': f'{src} (R2B part 3a, picked by the user 2026-12-17)', 'targets':
           {'text': 9.0, 'colour': T_NORMAL, 'bright': T_BRIGHT, 'bright_black': T_DIM, 'bar_under_black': 4.5}, **rep}
    files = {out / f'{stem}.colorscheme': scheme, out / f'{human}.profile': prof,
             out / f'{stem}.contrast.json': json.dumps(rep, indent=1) + '\n'}
    if check:
        stale = [p.name for p, t in files.items() if not p.exists() or p.read_text() != t]
        print('stale: ' + ', '.join(stale) if stale else 'up to date')
        return 1 if stale else 0
    for p, t in files.items():
        p.write_text(t); print('wrote', p)
    print('fails', rep['fails'])
    return 1 if rep['fails'] else 0


def main():
    if '--ship' in sys.argv:
        sys.exit(ship('--check' in sys.argv))
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    allrep = {}
    for name, spec in PROPOSALS.items():
        scheme, prof, rep = build(name, spec)
        (out / f'{name}.colorscheme').write_text(scheme)
        (out / f'{name}.profile').write_text(prof)
        allrep[name] = {k: v for k, v in rep.items() if not k.startswith('_')}
    (out / 'contrast.json').write_text(json.dumps(allrep, indent=1))
    for n, r in allrep.items():
        print(n, 'text', r['text'], 'min colour', min(r[k] for k in ORDER), 'min bright', min(r[k + '_bright'] for k in ORDER),
              'dim', r['bright_black'], 'min bar', min(r[k + '_as_bar_under_black'] for k in ORDER), 'fails', r['fails'])


if __name__ == '__main__':
    main()
