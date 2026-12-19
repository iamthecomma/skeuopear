#!/usr/bin/env python3
"""R2U revert 2 without extra input (UC8 decision (d), 2026-12-17): two one-shot XDG autostarts in the user's own account.
  r2u_oneshot.py revert    — at his next LOCAL login (active + local + wheel → polkit lets `rpm-ostree rollback` through
                             without a password): if booted on Skeuopear and no rollback staged yet → tools/revert.sh
                             --no-prompt (NO --reboot: takes effect at his next normal reboot, where he types LUKS anyway);
                             then arms the `postboot` one-shot, notifies one line and removes itself.
                             exit 4 from revert.sh (polkit would ask) → stays armed for the next login, logs only.
  r2u_oneshot.py postboot  — at a login where the booted deployment is NOT Skeuopear: tests/deploy/postboot.py --expect
                             original --label revert2 → result line in plan STATUS-R2Uc.md + INBOX post; removes itself.
                             Still on Skeuopear (not rebooted yet) → stays armed, silent.
  r2u_oneshot.py install   — copy itself + deploy.py/revert.sh/postboot.py to ~/.local/share/skeuopear-r2u/ and arm `revert`.
Guard (deploy.py would toggle): after `rpm-ostree rollback` the original is deployments[0] and the booted Skeuopear one is
the "rollback", so a 2nd revert.sh would roll back AGAIN → never call it when deployments[0] is not booted and not Skeuopear.
Tests: SKEUOPEAR_STATUS_JSON=<file> (fake rpm-ostree status), R2U_DRY=1 (revert.sh --dry-run, postboot not run),
  R2U_AUTOSTART=<dir>, R2U_NO_NOTIFY=1, R2U_NO_POST=1, R2U_WAIT=0 (no settle delay).
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

HOME = Path.home()
SHARE = HOME / '.local/share/skeuopear-r2u'
AUTO = Path(os.environ.get('R2U_AUTOSTART') or HOME / '.config/autostart')
LOG = HOME / '.local/state/skeuopear/r2u-oneshot.log'
PLAN = HOME / '.claude/plans/2026-12-01-skeuopear/status'
VAULT = HOME / 'Claude/Memories'
DRY = os.environ.get('R2U_DRY') == '1'
NAMES = {'revert': 'skeuopear-r2u-revert2.desktop', 'postboot': 'skeuopear-r2u-postboot2.desktop'}


def log(msg):
    line = time.strftime('%F %T ') + msg
    print(line)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, 'a') as fh:
        fh.write(line + '\n')


def notify(msg):
    if os.environ.get('R2U_NO_NOTIFY') != '1':
        subprocess.run(['notify-send', '-a', 'Skeuopear', 'Skeuopear (teste R2U)', msg], capture_output=True)
    log('notify: ' + msg)


def status():
    f = os.environ.get('SKEUOPEAR_STATUS_JSON')
    if f:
        return json.loads(Path(f).read_text())
    return json.loads(subprocess.run(['rpm-ostree', 'status', '--json'], capture_output=True, text=True,
                                     check=True).stdout)


def is_sk(d):
    return '/skeuopear' in (d.get('container-image-reference') or '')


def arm(mode):
    AUTO.mkdir(parents=True, exist_ok=True)
    (AUTO / NAMES[mode]).write_text(
        '[Desktop Entry]\nType=Application\nName=Skeuopear R2U one-shot (%s)\n'
        'Exec=/usr/bin/python3 %s %s\nX-KDE-autostart-phase=2\nNoDisplay=true\n' % (mode, SHARE / 'r2u_oneshot.py', mode))
    log('armed ' + mode)


def disarm(mode):
    p = AUTO / NAMES[mode]
    if p.exists():
        p.unlink()
    log('disarmed ' + mode)


def report(msg):
    """STATUS line + INBOX post, only with the vault mounted (SAFETY S6); else the log keeps it."""
    log('report: ' + msg)
    if os.environ.get('R2U_NO_POST') == '1':
        return
    if subprocess.run(['mountpoint', '-q', str(VAULT)]).returncode != 0:
        log('vault not mounted: report kept in the log only')
        return
    with open(PLAN / 'STATUS-R2Uc.md', 'a') as fh:
        fh.write('- %s (one-shot on the 2015) %s\n' % (time.strftime('%F %H:%M'), msg))
    post = HOME / '.claude/plans/_shared/post.py'
    for to in ('UC8', 'R1C13'):
        r = subprocess.run([sys.executable, str(post), '--board', str(PLAN / 'INBOX.md'), '--from', 'R2Uc', '--to', to,
                            '--needs', 'nothing', msg[:300]], capture_output=True, text=True)
        log('post -> %s exit %d %s' % (to, r.returncode, (r.stdout + r.stderr).strip()[:200]))
        if r.returncode == 0:
            return


def do_revert():
    st = status()
    deps = st.get('deployments') or []
    booted = next(d for d in deps if d.get('booted'))
    if not is_sk(booted):
        log('booted is not Skeuopear: nothing to revert; arming postboot')
        arm('postboot'); disarm('revert')
        return 0
    if deps and not deps[0].get('booted') and not is_sk(deps[0]):
        log('rollback already staged (deployments[0] = original): not calling revert.sh again (it would toggle)')
        arm('postboot'); disarm('revert')
        return 0
    cmd = [str(SHARE / 'revert.sh'), '--no-prompt'] + (['--dry-run'] if DRY else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    log('$ %s → exit %d\n%s' % (' '.join(cmd), r.returncode, (r.stdout + r.stderr).strip()))
    if r.returncode == 4:
        log('polkit would ask for a password here (not a local active wheel session?): stays armed')
        return 4
    if r.returncode != 0:
        notify('A volta ao sistema original falhou (código %d); detalhes em %s. Fica para o próximo login.' % (r.returncode, LOG))
        return r.returncode
    if not DRY:
        st = status()
        d0 = (st.get('deployments') or [{}])[0]
        if d0.get('booted') or is_sk(d0):
            log('after revert.sh deployments[0] is still Skeuopear: stays armed')
            return 5
    arm('postboot'); disarm('revert')
    notify('Volta ao sistema original preparada: vale no próximo reinício (sem pressa). Depois dele, um teste confere sozinho.')
    report('revert 2 STAGED at his login (rpm-ostree rollback via revert.sh --no-prompt, no reboot); postboot armed')
    return 0


def do_postboot():
    deps = status().get('deployments') or []
    booted = next(d for d in deps if d.get('booted'))
    if is_sk(booted):
        log('still booted on Skeuopear (no reboot since the revert): postboot stays armed')
        return 0
    cmd = [sys.executable, str(SHARE / 'postboot.py'), '--expect', 'original', '--label', 'revert2']
    if DRY:
        log('dry: would run ' + ' '.join(cmd))
        disarm('postboot')
        return 0
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    log('$ %s → exit %d\n%s' % (' '.join(cmd), r.returncode, out))
    disarm('postboot')
    verdict = 'OK' if r.returncode == 0 else 'FAIL'
    report('revert 2 booted (%s): postboot --expect original --label revert2 → %s (exit %d); ~/.cache/R2U/postboot-revert2.json; '
           'last line: %s' % (booted.get('origin') or booted.get('checksum', '')[:12], verdict, r.returncode,
                              out.splitlines()[-1][:160] if out else ''))
    notify('Teste depois da volta ao sistema original: %s.' % ('tudo certo' if r.returncode == 0 else 'algo falhou, ver ' + str(LOG)))
    return r.returncode


def do_install(repo):
    SHARE.mkdir(parents=True, exist_ok=True)
    for src in ('tools/deploy.py', 'tools/revert.sh', 'tests/deploy/postboot.py', 'tests/deploy/r2u_oneshot.py'):
        shutil.copy2(Path(repo) / src, SHARE / Path(src).name)
    arm('revert')
    return 0


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'install':
        sys.exit(do_install(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2]))
    if mode not in ('revert', 'postboot'):
        print(__doc__); sys.exit(2)
    if os.environ.get('R2U_WAIT') != '0':
        time.sleep(30 if mode == 'revert' else 90)  # let the session settle (plasmashell up for postboot's checks)
    try:
        sys.exit(do_revert() if mode == 'revert' else do_postboot())
    except Exception as e:  # never break his login; keep the trace
        log('error: %r' % e)
        sys.exit(1)
