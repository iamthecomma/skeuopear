#!/usr/bin/env python3
"""INST4 (2026-12-18/19): one-shot post-boot check after the 4th install on the 2015 (main = run2 a17c6ac, GATE1's final image).
Adds to the INST3 pattern (postboot.py now also runs desktop_ready_check.py (BOOT2) and login_screen_check.py (GREET1)):
  UPD2   = a fresh login's app-org.kde.discover.notifier@autostart.service runs in skeuopear\x2dupdates.slice (GOAL-LIST #66).
  SEARCH = Meta+Space belongs to skeuopear-search (kglobalshortcutsrc, service active, no "could not register" warning).
  DOCK2  = passive (SAFETY S9: we never open Launchpad on his screen): after the checks, watch his own session up to 4 h for
           macdock's "Launchpad hidden" journal line; 2 s later sample macdock CPU over 3 windows of 4 s. DOCK2's bug drew 60 fps
           forever after a close (~15 % of a core); fixed = idle (< 3 %). No close in 4 h → reports "not decisive" + timeline.
Original INST3 text:
INST3 (2026-12-18): one-shot post-boot check after the 3rd install on the 2015 (run2 e7a20fe: INST2 + BUGW9..LPAD1), run
by an XDG autostart in the user's own account (pattern of inst1_oneshot.py). Also records BUGS gap (i):
  FRZ2  = the previous boot's shutdown (journalctl -b -1): seconds from logind "System is rebooting/powering down" to the
          last entry, stop timeouts ("timed out. Aborting", "A stop job is running"), SIGABRT/SIGKILL kills, longest gap.
  DOCK1 = macdock idle CPU % (utime+stime from /proc over 5 windows of 60 s; the minimum is the idle figure, since input
          only adds CPU; no idle-time API on Wayland) and RSS; written to RUN2/INST4-postboot.md.
  inst4_oneshot.py measure         — run FRZ2 + DOCK1 now (prints the markdown; baseline on the current boot).
  inst4_oneshot.py install [repo]  — copy itself + postboot.py to ~/.local/share/skeuopear-inst4/ and arm the autostart.
  inst4_oneshot.py postboot        — at a login: booted = Skeuopear at DIGEST → tests/deploy/postboot.py --expect skeuopear
                                     --digest DIGEST --label inst4 → line in plan STATUS-INST4.md + INBOX post, notify,
                                     remove itself. Not rebooted yet (the install still pending) → stays armed, silent.
                                     Booted something else with nothing pending → reports that and removes itself.
Tests: SKEUOPEAR_STATUS_JSON=<file>, INST4_AUTOSTART=<dir>, INST4_DRY=1, INST4_NO_NOTIFY=1, INST4_NO_POST=1, INST4_WAIT=0.
"""
import json, os, re, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

DIGEST = 'sha256:94eb3816cd5ae5e2d576c22c02b6b50df022c67d0b5622a0b4c20083cab91479'  # main=run2 a17c6ac (GATE1 final), CI 50423988100
HOME = Path.home()
SHARE = HOME / '.local/share/skeuopear-inst4'
AUTO = Path(os.environ.get('INST4_AUTOSTART') or HOME / '.config/autostart')
NAME = 'skeuopear-inst4-postboot.desktop'
LOG = HOME / '.local/state/skeuopear/inst4-oneshot.log'
PLAN = HOME / '.claude/plans/2026-12-01-skeuopear/status'
VAULT = HOME / 'Claude/Memories'
DRY = os.environ.get('INST4_DRY') == '1'


def log(msg):
    line = time.strftime('%F %T ') + msg
    print(line)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, 'a') as fh:
        fh.write(line + '\n')


def notify(msg):
    if os.environ.get('INST4_NO_NOTIFY') != '1':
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


def coordinator():
    try:
        return (PLAN / 'COORDINATOR').read_text().split()[0]
    except Exception:
        return 'R1C23'


def upd2(wait=120):
    """Discover notifier cgroup at this login (it may start late: poll up to `wait` s)."""
    unit = 'app-org.kde.discover.notifier@autostart.service'
    cg = ''
    for _ in range(max(1, wait // 10)):
        r = subprocess.run(['systemctl', '--user', 'show', '-p', 'ControlGroup', '--value', unit], capture_output=True,
                           text=True)
        cg = r.stdout.strip()
        if cg:
            break
        time.sleep(10)
    ok = 'skeuopear\\x2dupdates.slice' in cg
    return {'ok': ok, 'detail': cg or 'notifier unit not running after %d s' % wait}


def search():
    """Meta+Space → skeuopear-search: service active + the only kglobalshortcutsrc entry holding Meta+Space is its."""
    act = subprocess.run(['systemctl', '--user', 'is-active', 'skeuopear-search.service'], capture_output=True,
                         text=True).stdout.strip()
    run = subprocess.run(['pgrep', '-x', '-u', str(os.getuid()), 'skeuopear-searc'], capture_output=True,
                         text=True).stdout.split()  # comm is cut at 15 chars
    owners, group = [], ''
    rc = HOME / '.config/kglobalshortcutsrc'
    for line in (rc.read_text(errors='replace').splitlines() if rc.exists() else []):
        if line.startswith('['):
            group = line.strip('[]')
        elif '=' in line and not line.startswith('_k_friendly_name'):
            first = line.split('=', 1)[1].split(',')[0]
            if 'Meta+Space' in first.split('\t'):
                owners.append('%s/%s' % (group, line.split('=', 1)[0]))
    warn = subprocess.run(['journalctl', '--user', '-b', '--no-pager', '-q', '-g', 'could not register Meta\\+Space'],
                          capture_output=True, text=True).stdout.strip()
    ok = (act == 'active' or bool(run)) and len(owners) == 1 and 'search' in owners[0].lower() and not warn
    return {'ok': ok, 'detail': 'service %s, process %s; Meta+Space owners %s%s' % (act, ','.join(run) or 'none', owners or 'none', '; WARN ' + warn[:120] if warn else '')}


def macdock_cpu(windows=3, secs=4):
    r = subprocess.run(['pgrep', '-x', '-u', str(os.getuid()), 'macdock'], capture_output=True, text=True)
    pid, hz = (r.stdout.split() or [None])[0], os.sysconf('SC_CLK_TCK')
    if not pid:
        return None

    def cpu():
        f = Path('/proc/%s/stat' % pid).read_text().rsplit(')', 1)[1].split()
        return (int(f[11]) + int(f[12])) / hz
    out = []
    for _ in range(windows):
        c0, t0 = cpu(), time.monotonic()
        time.sleep(secs)
        out.append(round(100 * (cpu() - c0) / (time.monotonic() - t0), 2))
    return out


def dock2_watch(limit_s=4 * 3600, poll=20):
    """Wait for his first Launchpad close (macdock journal line), then measure the Dock idle CPU. Never drives the screen."""
    since = time.strftime('%Y-%m-%d %H:%M:%S')
    t_end, timeline = time.monotonic() + limit_s, []
    while time.monotonic() < t_end:
        r = subprocess.run(['journalctl', '--user', '-b', '--since', since, '--no-pager', '-q', '-o', 'cat',
                            '-g', 'macdock: Launchpad hidden'], capture_output=True, text=True)
        if r.stdout.strip():
            time.sleep(2)
            w = macdock_cpu(3, 4)
            if w is None:
                return 'DOCK2: macdock not running at the check'
            ok = max(w) < 3.0
            return ('DOCK2 after his Launchpad close: macdock CPU %s %% of a core over 3×4 s → %s (bug = ~15 %%, 60 fps '
                    'forever; proxy for "0 frames": CPU, not a frame count)' % (w, 'OK idle' if ok else 'FAIL busy'))
        w = macdock_cpu(1, 4)
        if w:
            timeline.append(w[0])
        time.sleep(poll)
    return ('DOCK2: not decisive — no Launchpad close logged in %d h; macdock 4 s samples min/median/max %s %% (n=%d)'
            % (limit_s // 3600, (min(timeline), sorted(timeline)[len(timeline) // 2], max(timeline)) if timeline else '-',
               len(timeline)))


def report(msg):
    """STATUS line + INBOX post, only with the vault mounted (SAFETY S6); else the log keeps it."""
    log('report: ' + msg)
    if os.environ.get('INST4_NO_POST') == '1':
        return
    if subprocess.run(['mountpoint', '-q', str(VAULT)]).returncode != 0:
        log('vault not mounted: report kept in the log only')
        return
    with open(PLAN / 'STATUS-INST4.md', 'a') as fh:
        fh.write('- %s (one-shot on the 2015) %s\n' % (time.strftime('%F %H:%M'), msg))
    r = subprocess.run([sys.executable, str(HOME / '.claude/plans/_shared/post.py'), '--board', str(PLAN / 'INBOX.md'),
                        '--from', 'INST4', '--to', coordinator(), '--needs', 'nothing', msg[:300]], capture_output=True, text=True)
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
    what = os.environ.get('INST4_LABEL') or 'INST4 postboot (booted %s)' % DIGEST[7:19]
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
    if os.environ.get('INST4_NO_POST') == '1':
        log('no-post: RUN2 report not written\n' + md)
        return
    if subprocess.run(['mountpoint', '-q', str(VAULT)]).returncode != 0:
        log('vault not mounted: RUN2 report kept in the log only\n' + md)
        return
    out = PLAN / 'RUN2/INST4-postboot.md'
    old = out.read_text() if out.exists() else '# INST4 postboot — final run2 a17c6ac on the 2015: postboot (incl. BOOT2 desktop, GREET1 login screen), FRZ2, DOCK1, UPD2, SEARCH, DOCK2\n\n'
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
        report('INST4 boot: booted is NOT Skeuopear@%s (%s) and it is no longer pending — reverted or replaced before '
               'the check; postboot not run' % (DIGEST[:19], booted.get('container-image-reference') or booted.get('origin')))
        return 3
    (HOME / '.cache/R2U').mkdir(parents=True, exist_ok=True)  # postboot.py writes its JSON there
    cmd = [sys.executable, str(SHARE / 'postboot.py'), '--expect', 'skeuopear', '--digest', DIGEST, '--label', 'inst4']
    if DRY:
        log('dry: would run ' + ' '.join(cmd))
        disarm()
        return 0
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    try:
        md, f, d = measure('-1', int(os.environ.get('INST4_WINDOWS', '5')))
        write_run2(md)
        extra = ' FRZ2 %s; DOCK1 %s.' % ('%.1f s, %d timeouts' % (f['seconds'], len(f['timeouts'])) if 'seconds' in f
                                        else f.get('error', '?'),
                                        '%.2f %% idle, %d MB' % (d['idle_pct'], d['rss_mb']) if 'idle_pct' in d
                                        else d.get('error', '?'))
    except Exception as e:
        extra = ' measure error %r' % e
    try:
        u, q = upd2(), search()
        ok_x = u['ok'] and q['ok']
        extra += ' UPD2 %s (%s); SEARCH %s (%s).' % ('OK' if u['ok'] else 'FAIL', u['detail'][-90:],
                                                   'OK' if q['ok'] else 'FAIL', q['detail'][:120])
        write_run2('- UPD2 notifier: %s — `%s`\n- SEARCH Meta+Space: %s — %s\n' % (
            'OK' if u['ok'] else 'FAIL', u['detail'], 'OK' if q['ok'] else 'FAIL', q['detail']))
    except Exception as e:
        ok_x, extra = False, extra + ' extras error %r' % e
    log('measure:' + extra)
    log('$ %s → exit %d\n%s' % (' '.join(cmd), r.returncode, out))
    disarm()
    verdict = 'OK' if r.returncode == 0 and ok_x else 'FAIL'
    report('INST4 booted Skeuopear@%s (%s): postboot --label inst4 → %s (exit %d); ~/.cache/R2U/postboot-inst4.json; %s'
           % (DIGEST[7:19], booted.get('version'), verdict, r.returncode, out.splitlines()[-1][:120] if out else '') + extra + ' RUN2/INST4-postboot.md')
    notify('Skeuopear instalado: teste automático %s.' % ('tudo certo' if verdict == 'OK' else 'achou falhas, ver ' + str(LOG)))
    if os.environ.get('INST4_NO_DOCK2') != '1':
        line = dock2_watch(int(os.environ.get('INST4_DOCK2_LIMIT', str(4 * 3600))))
        write_run2('- ' + line + '\n')
        report('INST4 ' + line)
    return r.returncode if verdict == 'OK' else (r.returncode or 1)


def do_install(repo):
    SHARE.mkdir(parents=True, exist_ok=True)
    for src in ('tests/deploy/postboot.py', 'tests/deploy/inst4_oneshot.py', 'tests/deploy/desktop_ready_check.py',
                'tests/deploy/login_screen_check.py'):
        shutil.copy2(Path(repo) / src, SHARE / Path(src).name)
    AUTO.mkdir(parents=True, exist_ok=True)
    (AUTO / NAME).write_text('[Desktop Entry]\nType=Application\nName=Skeuopear INST4 one-shot (postboot)\n'
                             'Exec=/usr/bin/python3 %s postboot\nX-KDE-autostart-phase=2\nNoDisplay=true\n'
                             % (SHARE / 'inst4_oneshot.py'))
    log('armed postboot')
    return 0


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'install':
        sys.exit(do_install(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2]))
    if mode == 'measure':
        md, f, d = measure(sys.argv[2] if len(sys.argv) > 2 else '-1', int(os.environ.get('INST4_WINDOWS', '5')))
        print(md)
        if os.environ.get('INST4_WRITE') == '1':
            write_run2(md)
        sys.exit(0)
    if mode != 'postboot':
        print(__doc__); sys.exit(2)
    if os.environ.get('INST4_WAIT') != '0':
        time.sleep(90)  # let the session settle (plasmashell up for postboot's checks)
    try:
        sys.exit(do_postboot())
    except Exception as e:  # never break his login; keep the trace
        log('error: %r' % e)
        sys.exit(1)
