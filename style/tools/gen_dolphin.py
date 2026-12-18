#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate Dolphin data for Skeuopear (D1 answer: Dolphin = theme + settings, no Split button in the bar; R2-3: toolbar and
settings follow the user's tuned Mountain Lion Dolphin mod, measured in plans/…/status/RUN2/R2DO-spec.md).

Usage: python3 style/tools/gen_dolphin.py OUTDIR [--dolphin /usr/bin/dolphin]
Writes OUTDIR/dolphinrc (settings), OUTDIR/kxmlgui5/dolphin/dolphinui.rc (toolbar) and OUTDIR/kdeglobals (Open/Save dialog
settings of the mod: fixed 22 px places icons — with auto-resize KIO grew them to 48 px in a narrow column).

The toolbar file is the INSTALLED Dolphin's own dolphinui.rc (read out of its Qt resources, so it always matches the
Dolphin version and its menus) with its main toolbar replaced by BAR (the mod's order without Split) and icon-only
priorities for those buttons; menus untouched. Same version number as
the installed one, so KXMLGUI takes the local copy, and a newer Dolphin (higher version) wins over it until regenerated.
Install: OUTDIR/dolphinrc → ~/.config/dolphinrc (merge), OUTDIR/kdeglobals → ~/.config/kdeglobals (merge the group),
OUTDIR/kxmlgui5 → ~/.local/share/kxmlgui5.
"""
import importlib.util, pathlib, re, subprocess, sys

# the mod's bar (back|forward · icons|compact|details · path · search · new tab · menu), Split left out (decided alone,
# approved R2-3). No separators: groups are drawn by the style (joined segments, 6 px between groups).
BAR = ('go_back', 'go_forward', 'icons', 'compact', 'details', 'url_navigators', 'toggle_search', 'new_tab', 'hamburger_menu')
ICON_ONLY = ('go_back', 'go_forward', 'icons', 'compact', 'details', 'toggle_search', 'new_tab')
PLACES_ICON = 20  # the mod's sidebar rows are 28 px apart; KIO's row = max(icon, font height 16 with Ubuntu 10) + 8
SETTINGS = {  # dolphin_generalsettings.kcfg [General]
    'ShowSelectionToggle': 'false',   # no tick-circle on hover (Finder has none)
    'ShowZoomSlider': 'false',
    'ShowStatusBar': 'FullWidth',      # Finder's bottom bar spans the window
    'ShowFullPath': 'false',
}
FILE_DIALOG = {  # kdeglobals [KFileDialog Settings] (KIO's Open/Save dialog), the mod's values
    'Places Icons Auto-resize': 'false', 'Places Icons Static Size': '22',
    'Breadcrumb Navigation': 'false',  # the mod's dialogs show the editable full path, not a breadcrumb
}
ICONS_MODE = {  # dolphin_iconsmodesettings.kcfg [IconsMode] — the mod's grid (64 px icons there; 72 here, R3D), 2 label lines, narrow cells
    'IconSize': '72', 'PreviewSize': '72', 'MaximumTextLines': '2', 'TextWidthIndex': '0',  # R3D (user pin 5, 2026-12-17): folders "a bit bigger" than the mod's 64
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


_m = pathlib.Path(__file__).resolve().parents[2] / 'shell/delete-helper/data/kconf_update/merge_action_props.py'
_spec = importlib.util.spec_from_file_location('merge_action_props', _m); MERGE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MERGE)
SHORTCUTS = {'deletefile': '', 'edit_cut': 'Ctrl+X', 'servicemenu_skeuopear-delete.desktop::delete': 'Shift+Del'}


def main():
    out = pathlib.Path(sys.argv[1])
    binary = sys.argv[sys.argv.index('--dolphin') + 1] if '--dolphin' in sys.argv else '/usr/bin/dolphin'
    rc = ui_rc(binary)
    bar = re.search(r'(<ToolBar[^>]*name="mainToolBar"[^>]*>)(.*?)(</ToolBar>)', rc, re.S)
    title = re.search(r'\s*<text[^>]*>.*?</text>', bar.group(2), re.S)
    new_bar = bar.group(1) + (title.group(0) if title else '') + ''.join(f'\n  <Action name="{a}"/>' for a in BAR) + '\n ' + bar.group(3)
    rc = rc[:bar.start()] + new_bar + rc[bar.end():]
    # icon-only buttons: priority 0 (LowPriority) in the Default scheme, merged with what the stock file already sets
    props = re.search(r'<ActionProperties[^>]*>(.*?)</ActionProperties>', rc, re.S)
    lines = [f'  <Action name="{a}" priority="0"/>' for a in ICON_ONLY]
    # Fast Delete (FILES1): Shift+Del = Delete Immediately… through shell/delete-helper (Dolphin's service-menu shortcut,
    # ServiceMenuShortcutManager: name servicemenu_<file>.desktop::<action>); the stock "deletefile" action (KStandardAction::DeleteFile) gives the key up
    # (two actions on one key = neither fires; Cut's alternate Shift+Del too — KStandardShortcut Cut = Ctrl+X, Shift+Del). Del stays Dolphin's own Move to Trash: an instant rename, with Undo.
    if props:
        body = props.group(1)
        for a in ICON_ONLY:
            body = re.sub(r'\n\s*<Action (?=[^>]*name="%s")[^>]*/>' % re.escape(a), '', body)
        rc = rc[:props.start(1)] + '\n' + '\n'.join(lines) + body + rc[props.end(1):]
    else:
        rc = rc.replace('</gui>', ' <ActionProperties scheme="Default">\n' + '\n'.join(lines) + '\n </ActionProperties>\n</gui>')
    rc = MERGE.merge(rc, {a: {'shortcut': k} for a, k in SHORTCUTS.items()}, keep=False)
    p = out / 'kxmlgui5' / 'dolphin' / 'dolphinui.rc'
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(rc)
    (out / 'dolphinrc').write_text('[General]\n' + ''.join(f'{k}={v}\n' for k, v in SETTINGS.items())
                                   + '\n[IconsMode]\n' + ''.join(f'{k}={v}\n' for k, v in ICONS_MODE.items())
                                   + '\n[MainWindow][Toolbar mainToolBar]\nIconSize=16\n'
                                   + f'\n[PlacesPanel]\nIconSize={PLACES_ICON}\n')
    (out / 'kdeglobals').write_text('[KFileDialog Settings]\n' + ''.join(f'{k}={v}\n' for k, v in FILE_DIALOG.items()))
    print('wrote', p, 'and', out / 'dolphinrc', out / 'kdeglobals', '— toolbar:', ' '.join(re.findall(r'Action name="(\w+)"', new_bar)))


if __name__ == '__main__':
    main()
