#!/usr/bin/env python3
"""INST3 (2026-12-18): one-shot post-boot check after the 3rd install on the 2015 (run2 e7a20fe: INST2 + BUGW9..LPAD1), run
by an XDG autostart in the user's own account (pattern of inst1_oneshot.py). Also records BUGS gap (i):
  FRZ2  = the previous boot's shutdown (journalctl -b -1): seconds from logind "System is rebooting/powering down" to the
          last entry, stop timeouts ("timed out. Aborting", "A stop job is running"), SIGABRT/SIGKILL kills, longest gap.
  DOCK1 = macdock idle CPU % (utime+stime from /proc over 5 windows of 60 s; the minimum is the idle figure, since input
          only adds CPU; no idle-time API on Wayland) and RSS; written to RUN2/INST3-postboot.md.
  inst3_oneshot.py measure         — run FRZ2 + DOCK1 now (prints the markdown; baseline on the current boot).
  inst3_oneshot.py install [repo]  — copy itself + postboot.py to ~/.local/share/skeuopear-inst3/ and arm the autostart.
  inst3_oneshot.py postboot        — at a login: booted = Skeuopear at DIGEST → tests/deploy/postboot.py --expect skeuopear
                                     --digest DIGEST --label inst3 → line in plan STATUS-INST3.md + INBOX post, notify,
                                     remove itself. Not rebooted yet (the install still pending) → stays armed, silent.
                                     Booted something else with nothing pending → reports that and removes itself.
Tests: SKEUOPEAR_STATUS_JSON=<file>, INST3_AUTOSTART=<dir>, INST3_DRY=1, INST3_NO_NOTIFY=1, INST3_NO_POST=1, INST3_WAIT=0.
"""
import json, os, re, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

DIGEST = 'sha256:a546e624f3575fccc8da68e64268c371d3b3e83b64422c639d3928e18b5853ff'  # run2 e7a20fe (LPAD1), CI 50310833828
HOME = Path.home()
SHARE = HOME / '.local/share/skeuopear-inst3'
AUTO = Path(os.environ.get('INST3_AUTOSTART') or HOME / '.config/autostart')
NAME = 'skeuopear-inst3-postboot.desktop'
LOG = HOME / '.local/state/skeuopear/inst3-oneshot.log'
PLAN = HOME / '.claude/plans/2026-12-01-skeuopear/status'
VAULT = HOME / 'Claude/Memories'
DRY = os.environ.get('INST3_DRY') == '1'


def log(msg):
    line = time.strftime('%F %T ') + msg
    print(line)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, 'a') as fh:
        fh.write(line + '\n')


def notify(msg):
    if os.environ.get('INST3_NO_NOTIFY') != '1':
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
    if os.environ.get('INST3_NO_POST') == '1':
        return
    if subprocess.run(['mountpoint', '-q', str(VAULT)]).returncode != 0:
        log('vault not mounted: report kept in the log only')
        return
    with open(PLAN / 'STATUS-INST3.md', 'a') as fh:
        fh.write('- %s (one-shot on the 2015) %s\n' % (time.strftime('%F %H:%M'), msg))
    r = subprocess.run([sys.executable, str(HOME / '.claude/plans/_shared/post.py'), '--board', str(PLAN / 'INBOX.md'),
                        '--from', 'INST3', '--to', 'R1C19', '--needs', 'nothing', msg[:300]], capture_output=True, text=True)
    log('post exit %d %s' % (r.returncode, (r.stdout + r.stderr).strip()[:200]))


def frz2(boot='-1'):
    """Shutdown of boot `boot`: returns dict (seconds, timeouts, kills, longest gap)."""
    r = subprocess.run(['journalctl', '-b', boot, '-o', 'short-iso-precise', '--no-pager', '-q'], capture_output=True,
                       text=True)
    lines = r.stdout.splitlines()
    ts = lambda l: datetime.fromisoformat(l.split(' ', 1)[0])
    start = None
    for i, l in enumerate(lines):
        if re.search(r'systemd-logind\[\d+\]: System is (rebooting|powering down)', l):
            start = i
    if start is None or not lines:
        return {'error': 'no "System is rebooting/powering down" in journalctl -b %s (%d lines, exit %d %s)'
                % (boot, len(lines), r.returncode, r.stderr.strip()[:120])}
    tail = [l for l in lines[start:] if l[:4].isdigit()]
    t0, t1 = ts(tail[0]), ts(tail[-1])
    gap, gap_at, prev = 0.0, '', t0
    for l in tail:
        t = ts(l)
        if (t - prev).total_seconds() > gap:
            gap, gap_at = (t - prev).total_seconds(), l[:200]
        prev = t
    pick = lambda rx: [l[:220] for l in tail if re.search(rx, l)]
    return {'boot': boot, 'start': tail[0][:32], 'seconds': round((t1 - t0).total_seconds(), 1),
            'timeouts': pick(r"timed out\. (Aborting|Killing)|A stop job is running|Timed out"),
            'kills': pick(r'with signal SIG(ABRT|KILL)'), 'longest_gap_s': round(gap, 1), 'longest_gap_before': gap_at}


def dock1(windows=5, secs=60):
    """macdock CPU % per window (one core = 100 %) and RSS; minimum window = idle figure."""
    r = subprocess.run(['pgrep', '-x', '-u', str(os.getuid()), 'macdock'], capture_output=True, text=True)
    pids = r.stdout.split()
    if not pids:
        return {'error': 'macdock not running in this session (Skeuopear shell gated off for this account?)'}
    pid, hz = pids[0], os.sysconf('SC_CLK_TCK')

    def cpu():
        f = Path('/proc/%s/stat' % pid).read_text().rsplit(')', 1)[1].split()
        return (int(f[11]) + int(f[12])) / hz
    out = []
    for _ in range(windows):
        c0, t0 = cpu(), time.monotonic()
        time.sleep(secs)
        out.append(round(100 * (cpu() - c0) / (time.monotonic() - t0), 2))
    st = Path('/proc/%s/status' % pid).read_text()
    rss = int(re.search(r'VmRSS:\s+(\d+)', st).group(1)) // 1024
    return {'pid': pid, 'windows_pct': out, 'idle_pct': min(out), 'rss_mb': rss}


def measure(boot='-1', windows=5):
    f, d = frz2(boot), dock1(windows)
    what = os.environ.get('INST3_LABEL') or 'INST3 postboot (booted %s)' % DIGEST[7:19]
    md = ['## %s — %s on %s' % (time.strftime('%F %H:%M'), what, os.uname().nodename)]
    if 'error' in f:
        md.append('- FRZ2: ' + f['error'])
    else:
        md.append('- FRZ2 shutdown of boot %s: **%.1f s** from logind reboot/poweroff (%s) to the last entry; %d stop '
                  'timeout(s), %d SIGABRT/SIGKILL kill(s); longest silence %.1f s before: `%s`'
                  % (f['boot'], f['seconds'], f['start'], len(f['timeouts']), len(f['kills']), f['longest_gap_s'],
                     f['longest_gap_before']))
        md += ['  - `%s`' % l for l in (f['timeouts'] + f['kills'])[:8]]
        md.append('  - verdict: %s' % ('OK (no 90 s / stop-sigterm waits)' if not f['timeouts'] and f['seconds'] < 30
                                       else 'CHECK (timeouts or > 30 s)'))
    if 'error' in d:
        md.append('- DOCK1: ' + d['error'])
    else:
        md.append('- DOCK1 macdock pid %s: idle CPU **%.2f %%** of one core (min of %d × 60 s windows %s; method: '
                  '/proc utime+stime; input during a window only raises it), RSS **%d MB**'
                  % (d['pid'], d['idle_pct'], len(d['windows_pct']), d['windows_pct'], d['rss_mb']))
    return '\n'.join(md) + '\n', f, d


def write_run2(md):
    if os.environ.get('INST3_NO_POST') == '1':
        log('no-post: RUN2 report not written\n' + md)
        return
    if subprocess.run(['mountpoint', '-q', str(VAULT)]).returncode != 0:
        log('vault not mounted: RUN2 report kept in the log only\n' + md)
        return
    out = PLAN / 'RUN2/INST3-postboot.md'
    old = out.read_text() if out.exists() else '# INST3 postboot — FRZ2 shutdown + DOCK1 idle on the 2015 (gap i)\n\n'
    out.write_text(old + md + '\n')
    log('wrote ' + str(out))


def do_postboot():
    deps = status().get('deployments') or []
    booted = next(d for d in deps if d.get('booted'))
    if not is_ours(booted):
        if any(is_ours(d) for d in deps if not d.get('booted')) and deps and is_ours(deps[0]):
            log('not rebooted yet (Skeuopear %s still pending): stays armed' % DIGEST[:19])
            return 0
        disarm()
        report('INST3 boot: booted is NOT Skeuopear@%s (%s) and it is no longer pending — reverted or replaced before '
               'the check; postboot not run' % (DIGEST[:19], booted.get('container-image-reference') or booted.get('origin')))
        return 3
    (HOME / '.cache/R2U').mkdir(parents=True, exist_ok=True)  # postboot.py writes its JSON there
    cmd = [sys.executable, str(SHARE / 'postboot.py'), '--expect', 'skeuopear', '--digest', DIGEST, '--label', 'inst3']
    if DRY:
        log('dry: would run ' + ' '.join(cmd))
        disarm()
        return 0
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    try:
        md, f, d = measure('-1', int(os.environ.get('INST3_WINDOWS', '5')))
        write_run2(md)
        extra = ' FRZ2 %s; DOCK1 %s.' % ('%.1f s, %d timeouts' % (f['seconds'], len(f['timeouts'])) if 'seconds' in f
                                        else f.get('error', '?'),
                                        '%.2f %% idle, %d MB' % (d['idle_pct'], d['rss_mb']) if 'idle_pct' in d
                                        else d.get('error', '?'))
    except Exception as e:
        extra = ' measure error %r' % e
    log('measure:' + extra)
    log('$ %s → exit %d\n%s' % (' '.join(cmd), r.returncode, out))
    disarm()
    verdict = 'OK' if r.returncode == 0 else 'FAIL'
    report('INST3 booted Skeuopear@%s (%s): postboot --label inst3 → %s (exit %d); ~/.cache/R2U/postboot-inst3.json; %s'
           % (DIGEST[7:19], booted.get('version'), verdict, r.returncode, out.splitlines()[-1][:120] if out else '') + extra + ' RUN2/INST3-postboot.md')
    notify('Skeuopear instalado: teste automático %s.' % ('tudo certo' if r.returncode == 0 else 'achou falhas, ver ' + str(LOG)))
    return r.returncode


def do_install(repo):
    SHARE.mkdir(parents=True, exist_ok=True)
    for src in ('tests/deploy/postboot.py', 'tests/deploy/inst3_oneshot.py'):
        shutil.copy2(Path(repo) / src, SHARE / Path(src).name)
    AUTO.mkdir(parents=True, exist_ok=True)
    (AUTO / NAME).write_text('[Desktop Entry]\nType=Application\nName=Skeuopear INST3 one-shot (postboot)\n'
                             'Exec=/usr/bin/python3 %s postboot\nX-KDE-autostart-phase=2\nNoDisplay=true\n'
                             % (SHARE / 'inst3_oneshot.py'))
    log('armed postboot')
    return 0


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'install':
        sys.exit(do_install(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2]))
    if mode == 'measure':
        md, f, d = measure(sys.argv[2] if len(sys.argv) > 2 else '-1', int(os.environ.get('INST3_WINDOWS', '5')))
        print(md)
        if os.environ.get('INST3_WRITE') == '1':
            write_run2(md)
        sys.exit(0)
    if mode != 'postboot':
        print(__doc__); sys.exit(2)
    if os.environ.get('INST3_WAIT') != '0':
        time.sleep(90)  # let the session settle (plasmashell up for postboot's checks)
    try:
        sys.exit(do_postboot())
    except Exception as e:  # never break his login; keep the trace
        log('error: %r' % e)
        sys.exit(1)
