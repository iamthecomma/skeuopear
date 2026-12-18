#!/usr/bin/env python3
"""G7 post-boot check on a real machine, run as the normal user (no root): after an install or a revert + reboot.
  postboot.py --expect skeuopear|original [--digest sha256:...] [--label NAME]
Checks (each listed in the JSON under "checks", FAIL lines on stdout, exit 1 if any FAIL):
  - booted deployment: Skeuopear image at the given digest, or the recorded original (~/.local/state/skeuopear/
    pre-install.json checksum); nothing staged/pending left behind
  - the user's layering carried over: requested packages + local packages + base removals equal the recorded ones
  - skeuopear only: every key of /usr/share/skeuopear/defaults.json read with kreadconfig6 under an EMPTY XDG_CONFIG_HOME
    (= what a brand-new account sees from /etc/xdg; no useradd needed), the session user units' files + enable links
  - session alive: kwin_wayland + plasmashell running; the menu bar window exists and ~/Desktop items are drawn
    (desktop_ready_check.py, BOOT2); login screen = lock screen look (login_screen_check.py, GREET1); coredumps and kwin/plasmashell error lines since boot (counted)
  - the user's own things: python3 PySide6 import, Fan Control (fanctl_agent.py or macfan.service, read only), tailscaled, user flatpaks
Output: ~/.cache/R2U/postboot-<label>.json
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path


def sh(*cmd, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout.strip()


a = sys.argv[1:]
opt = {a[i]: a[i + 1] for i in range(0, len(a) - 1, 2)}
expect, digest = opt.get('--expect'), opt.get('--digest', '')
label = opt.get('--label', expect)
if expect not in ('skeuopear', 'original'):
    sys.exit(__doc__)
pre = json.loads((Path.home() / '.local/state/skeuopear/pre-install.json').read_text())
st = json.loads(sh('rpm-ostree', 'status', '--json')[1])
deps = st['deployments']
booted = next(d for d in deps if d.get('booted'))
checks, fails = {}, []


def check(name, ok, detail=''):
    checks[name] = {'ok': bool(ok), 'detail': detail}
    if not ok:
        fails.append(f'FAIL {name}: {detail}')


ref = booted.get('container-image-reference', '') or booted.get('origin', '')
if expect == 'skeuopear':
    check('booted_is_skeuopear', 'skeuopear' in ref and (not digest or digest in ref), ref)
else:
    check('booted_is_original', booted['checksum'] == pre['checksum'] or booted.get('origin') == pre['origin'],
          f"{booted.get('origin')} {booted['checksum'][:12]} vs recorded {pre['checksum'][:12]}")
check('nothing_staged', not any(d.get('staged') for d in deps), [d.get('id') for d in deps if d.get('staged')])
for k in ('requested-packages', 'requested-local-packages', 'requested-base-removals'):
    have, want = sorted(booted.get(k) or []), sorted(pre.get(k) or [])
    # a request the new image already ships is dropped by rpm-ostree (python3-pyside6 since run2 a063c93): OK if installed
    gone = [p for p in want if p not in have]
    in_base = [p for p in gone if k == 'requested-packages' and sh('rpm', '-q', p)[0] == 0]
    extra = [p for p in have if p not in want]
    ok = not extra and sorted(gone) == sorted(in_base)
    check('layering_' + k, ok, f'{len(have)} same' if have == want else f'extra {extra} missing {gone} (of which in the image: {in_base})')

if expect == 'skeuopear':
    man = json.loads(Path('/usr/share/skeuopear/defaults.json').read_text())
    n, bad = 0, []
    with tempfile.TemporaryDirectory() as empty:
        # also drop the user's own entries (~/.config/kdedefaults sits first and shadows /etc/xdg; a new account's
        # kdedefaults comes from the default global theme = ours)
        dirs = ':'.join(x for x in os.environ.get('XDG_CONFIG_DIRS', '/etc/xdg').split(':') if not x.startswith(str(Path.home())))
        env = dict(os.environ, XDG_CONFIG_HOME=empty, XDG_CONFIG_DIRS=dirs or '/etc/xdg')
        for fname, groups in man['defaults'].items():
            for group, keys in groups.items():
                gargs = [x for g in group.split('][') for x in ('--group', g)]
                for key, want in keys.items():
                    n += 1
                    got = sh('kreadconfig6', '--file', fname, *gargs, '--key', key, env=env)[1]
                    if got != want:
                        bad.append(f'{fname} [{group}] {key}: want {want!r} got {got!r}')
    check('defaults_new_account', not bad, f'{n} keys, {len(bad)} wrong: {bad[:5]}')
    wants = Path('/usr/lib/systemd/user/plasma-workspace.target.wants')
    units = sorted(p.name for p in wants.glob('skeuopear*')) if wants.is_dir() else []
    broken = [u for u in units if not (wants / u).resolve().is_file()]
    check('session_units', units and not broken, f'{units} broken {broken}')
    active = {u: sh('systemctl', '--user', 'is-active', u)[1] for u in units}
    checks['session_units_active_for_me'] = {'ok': True, 'detail': active}  # info: his own theme may close the gate

for p in ('kwin_wayland', 'plasmashell'):
    check('running_' + p, sh('pgrep', '-x', p)[0] == 0)
# BOOT1/BOOT2 2026-12-18: the first login after INST3 had plasmashell running yet no menu bar window and no desktop
# icons. desktop_ready_check.py (next to this file, read-only: a KWin script that lists windows + plasmashell's
# accessibility tree) checks both; the desktop may still be starting when this runs: up to 4 tries, 15 s apart.
import time
ready = {}
for attempt in range(4):
    r = subprocess.run([sys.executable, '-I', str(Path(__file__).with_name('desktop_ready_check.py')), '--json'],
                       capture_output=True, text=True, timeout=120)
    try:
        ready = json.loads(r.stdout)
    except ValueError:
        ready = {k: {'ok': False, 'detail': f'no result (rc {r.returncode}): {r.stderr[-300:]}'}
                 for k in ('panel_window', 'desktop_icons')}
    if all(v['ok'] for v in ready.values()):
        break
    time.sleep(15)
for k in ('panel_window', 'desktop_icons'):
    v = ready.get(k, {'ok': False, 'detail': 'missing from desktop_ready_check output'})
    check(k, v['ok'], f"{v['detail']} (try {attempt + 1})")
# GREET1 2026-12-18: the login screen (plasmalogin greeter) showed Fedora's wallpaper, not the lock screen's.
# login_screen_check.py (next to this file, read-only) layers plasmalogin's config like the greeter and compares.
if expect == 'skeuopear':
    r = subprocess.run([sys.executable, '-I', str(Path(__file__).with_name('login_screen_check.py')), '--json'],
                       capture_output=True, text=True, timeout=60)
    try:
        ls = json.loads(r.stdout)
    except ValueError:
        ls = {'login_screen_theme': {'ok': False, 'detail': f'no result (rc {r.returncode}): {r.stderr[-300:]}'}}
    for k, v in ls.items():
        check(k, v['ok'], v['detail'])
_, cd = sh('coredumpctl', 'list', '-b', '--no-legend', '--no-pager')
check('no_coredumps_this_boot', not cd.strip(), cd[:400])
_, errs = sh('journalctl', '--user', '-b', '-p', 'err', '--no-pager', '-o', 'cat', '_COMM=kwin_wayland', '+', '_COMM=plasmashell')
checks['session_error_lines'] = {'ok': True, 'detail': f'{len(errs.splitlines()) if errs else 0} lines; first: {errs.splitlines()[:3] if errs else []}'}
check('pyside6_import', sh('python3', '-c', 'import PySide6')[0] == 0)
check('fan_control_running', sh('pgrep', '-f', 'fanctl_agent.py')[0] == 0 or sh('systemctl', 'is-active', 'macfan')[1] == 'active',
      'fanctl_agent.py (9,2) or macfan.service (2015)')
check('tailscaled_active', sh('systemctl', 'is-active', 'tailscaled')[1] == 'active')
_, fl = sh('flatpak', 'list', '--user', '--app', '--columns=application')
checks['user_flatpaks'] = {'ok': True, 'detail': fl.split()}

out = {'label': label, 'expect': expect, 'digest': digest, 'booted': {k: booted.get(k) for k in
       ('id', 'origin', 'container-image-reference', 'checksum', 'version')}, 'checks': checks, 'fails': fails}
dst = Path.home() / f'.cache/R2U/postboot-{label}.json'
dst.write_text(json.dumps(out, indent=1))
print('\n'.join(fails) or f'OK {len(checks)} checks', '->', dst)
sys.exit(1 if fails else 0)
