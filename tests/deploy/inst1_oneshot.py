#!/usr/bin/env python3
"""INST1 (2026-12-18): one-shot post-boot check after the first working install on the 2015, run by an XDG autostart in the
user's own account (pattern of r2u_oneshot.py).
  inst1_oneshot.py install [repo]  — copy itself + postboot.py to ~/.local/share/skeuopear-inst1/ and arm the autostart.
  inst1_oneshot.py postboot        — at a login: booted = Skeuopear at DIGEST → tests/deploy/postboot.py --expect skeuopear
                                     --digest DIGEST --label inst1 → line in plan STATUS-INST1.md + INBOX post, notify,
                                     remove itself. Not rebooted yet (the install still pending) → stays armed, silent.
                                     Booted something else with nothing pending → reports that and removes itself.
Tests: SKEUOPEAR_STATUS_JSON=<file>, INST1_AUTOSTART=<dir>, INST1_DRY=1, INST1_NO_NOTIFY=1, INST1_NO_POST=1, INST1_WAIT=0.
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

DIGEST = 'sha256:ce08fcf5f859b87b142817ae50a7aa22d632bde7b15541215b81fe8c7ff56aa3'  # run2 2ea0531, CI 50235087251
HOME = Path.home()
SHARE = HOME / '.local/share/skeuopear-inst1'
AUTO = Path(os.environ.get('INST1_AUTOSTART') or HOME / '.config/autostart')
NAME = 'skeuopear-inst1-postboot.desktop'
LOG = HOME / '.local/state/skeuopear/inst1-oneshot.log'
PLAN = HOME / '.claude/plans/2026-12-01-skeuopear/status'
VAULT = HOME / 'Claude/Memories'
DRY = os.environ.get('INST1_DRY') == '1'


def log(msg):
    line = time.strftime('%F %T ') + msg
    print(line)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, 'a') as fh:
        fh.write(line + '\n')


def notify(msg):
    if os.environ.get('INST1_NO_NOTIFY') != '1':
        subprocess.run(['notify-send', '-a', 'Skeuopear', 'Skeuopear', msg], capture_output=True)
    log('notify: ' + msg)


def status():
    f = os.environ.get('SKEUOPEAR_STATUS_JSON')
    if f:
        return json.loads(Path(f).read_text())
    return json.loads(subprocess.run(['rpm-ostree', 'status', '--json'], capture_output=True, text=True,
                                     check=True).stdout)


def is_ours(d):
    return DIGEST in (d.get('container-image-reference') or '') or d.get('container-image-reference-digest') == DIGEST


def disarm():
    p = AUTO / NAME
    if p.exists():
        p.unlink()
    log('disarmed')


def report(msg):
    """STATUS line + INBOX post, only with the vault mounted (SAFETY S6); else the log keeps it."""
    log('report: ' + msg)
    if os.environ.get('INST1_NO_POST') == '1':
        return
    if subprocess.run(['mountpoint', '-q', str(VAULT)]).returncode != 0:
        log('vault not mounted: report kept in the log only')
        return
    with open(PLAN / 'STATUS-INST1.md', 'a') as fh:
        fh.write('- %s (one-shot on the 2015) %s\n' % (time.strftime('%F %H:%M'), msg))
    r = subprocess.run([sys.executable, str(HOME / '.claude/plans/_shared/post.py'), '--board', str(PLAN / 'INBOX.md'),
                        '--from', 'INST1', '--to', 'R1C16', '--needs', 'nothing', msg[:300]], capture_output=True, text=True)
    log('post exit %d %s' % (r.returncode, (r.stdout + r.stderr).strip()[:200]))


def do_postboot():
    deps = status().get('deployments') or []
    booted = next(d for d in deps if d.get('booted'))
    if not is_ours(booted):
        if any(is_ours(d) for d in deps if not d.get('booted')) and deps and is_ours(deps[0]):
            log('not rebooted yet (Skeuopear %s still pending): stays armed' % DIGEST[:19])
            return 0
        disarm()
        report('INST1 boot: booted is NOT Skeuopear@%s (%s) and it is no longer pending — reverted or replaced before '
               'the check; postboot not run' % (DIGEST[:19], booted.get('container-image-reference') or booted.get('origin')))
        return 3
    (HOME / '.cache/R2U').mkdir(parents=True, exist_ok=True)  # postboot.py writes its JSON there
    cmd = [sys.executable, str(SHARE / 'postboot.py'), '--expect', 'skeuopear', '--digest', DIGEST, '--label', 'inst1']
    if DRY:
        log('dry: would run ' + ' '.join(cmd))
        disarm()
        return 0
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    log('$ %s → exit %d\n%s' % (' '.join(cmd), r.returncode, out))
    disarm()
    verdict = 'OK' if r.returncode == 0 else 'FAIL'
    report('INST1 booted Skeuopear@%s (%s): postboot --label inst1 → %s (exit %d); ~/.cache/R2U/postboot-inst1.json; %s'
           % (DIGEST[7:19], booted.get('version'), verdict, r.returncode, out.splitlines()[-1][:160] if out else ''))
    notify('Skeuopear instalado: teste automático %s.' % ('tudo certo' if r.returncode == 0 else 'achou falhas, ver ' + str(LOG)))
    return r.returncode


def do_install(repo):
    SHARE.mkdir(parents=True, exist_ok=True)
    for src in ('tests/deploy/postboot.py', 'tests/deploy/inst1_oneshot.py'):
        shutil.copy2(Path(repo) / src, SHARE / Path(src).name)
    AUTO.mkdir(parents=True, exist_ok=True)
    (AUTO / NAME).write_text('[Desktop Entry]\nType=Application\nName=Skeuopear INST1 one-shot (postboot)\n'
                             'Exec=/usr/bin/python3 %s postboot\nX-KDE-autostart-phase=2\nNoDisplay=true\n'
                             % (SHARE / 'inst1_oneshot.py'))
    log('armed postboot')
    return 0


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'install':
        sys.exit(do_install(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2]))
    if mode != 'postboot':
        print(__doc__); sys.exit(2)
    if os.environ.get('INST1_WAIT') != '0':
        time.sleep(90)  # let the session settle (plasmashell up for postboot's checks)
    try:
        sys.exit(do_postboot())
    except Exception as e:  # never break his login; keep the trace
        log('error: %r' % e)
        sys.exit(1)
