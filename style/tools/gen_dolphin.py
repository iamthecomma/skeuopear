#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate Dolphin data for Skeuopear (D1 answer: Dolphin = theme + settings, no Split button in the bar).

Usage: python3 style/tools/gen_dolphin.py OUTDIR [--dolphin /usr/bin/dolphin]
Writes OUTDIR/dolphinrc (settings) and OUTDIR/kxmlgui5/dolphin/dolphinui.rc (toolbar).

The toolbar file is the INSTALLED Dolphin's own dolphinui.rc (read out of its Qt resources, so it always matches the
Dolphin version and its menus) with split_view/split_stash removed and nothing else changed. Same version number as
the installed one, so KXMLGUI takes the local copy, and a newer Dolphin (higher version) wins over it until regenerated.
Install: OUTDIR/dolphinrc → ~/.config/dolphinrc (merge), OUTDIR/kxmlgui5 → ~/.local/share/kxmlgui5.
"""
import pathlib, re, subprocess, sys

DROP = ('split_view', 'split_stash')
PLACES_ICON = 16  # Finder sidebar: 16 px icons, rows size.sidebar_pitch (24) apart
SETTINGS = {  # dolphin_generalsettings.kcfg [General]
    'ShowSelectionToggle': 'false',   # no tick-circle on hover (Finder has none)
    'ShowZoomSlider': 'false',
    'ShowStatusBar': 'FullWidth',      # Finder's bottom bar spans the window
    'ShowFullPath': 'false',
}


def ui_rc(binary):
    """The desktop dolphinui.rc from the binary's zstd-compressed Qt resources (the one without position=Bottom)."""
    b = pathlib.Path(binary).read_bytes()
    found, i = [], 0
    while (i := b.find(b'\x28\xb5\x2f\xfd', i)) >= 0:
        r = subprocess.run(['zstd', '-dcq'], input=b[i:i + 400000], capture_output=True)
        if b'name="mainToolBar"' in r.stdout:
            found.append(r.stdout.decode())
        i += 4
    desk = [s for s in found if 'position="Bottom"' not in s.split('name="mainToolBar"')[0][-200:]]
    if len(desk) != 1:
        sys.exit(f'expected one desktop dolphinui.rc in {binary}, found {len(desk)}')
    return desk[0]


def main():
    out = pathlib.Path(sys.argv[1])
    binary = sys.argv[sys.argv.index('--dolphin') + 1] if '--dolphin' in sys.argv else '/usr/bin/dolphin'
    rc = ui_rc(binary)
    bar = re.search(r'<ToolBar[^>]*name="mainToolBar".*?</ToolBar>', rc, re.S)
    new_bar = re.sub(r'\n\s*<Action name="(%s)"\s*/>' % '|'.join(DROP), '', bar.group(0))
    rc = rc[:bar.start()] + new_bar + rc[bar.end():]
    p = out / 'kxmlgui5' / 'dolphin' / 'dolphinui.rc'
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(rc)
    (out / 'dolphinrc').write_text('[General]\n' + ''.join(f'{k}={v}\n' for k, v in SETTINGS.items())
                                   + f'\n[PlacesPanel]\nIconSize={PLACES_ICON}\n')
    print('wrote', p, 'and', out / 'dolphinrc', '— toolbar:', ' '.join(re.findall(r'Action name="(\w+)"', new_bar)))


if __name__ == '__main__':
    main()
