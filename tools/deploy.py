#!/usr/bin/python3
"""Install / revert Skeuopear on a Fedora Atomic (Kinoite) machine — one command each (gate G7).

    tools/install.sh [--image REF] [--follow] [--reboot] [--no-prompt] [--dry-run]
    tools/revert.sh  [--reboot] [--no-prompt] [--dry-run]

install: records the booted deployment (origin, checksum, layered packages, removals) in
  ~/.local/state/skeuopear/pre-install.json (only while NOT on Skeuopear, so a second install keeps the true
  original), then `rpm-ostree rebase ostree-unverified-registry:<image>@<digest>`. REF defaults to
  ghcr.io/iamthecomma/skeuopear:testing; a tag is resolved to its digest (skopeo) so the deployment is pinned
  (--follow keeps the tag instead, so `rpm-ostree upgrade` follows it). Layered packages and base removals carry over
  (rpm-ostree re-applies them on the new base). Reboot to use it.
revert, decided from `rpm-ostree status --json`:
  - a staged (not yet booted) Skeuopear deployment -> `rpm-ostree cleanup -p` (install cancelled, no reboot needed);
  - booted on Skeuopear, the previous deployment still on disk -> `rpm-ostree rollback` (Fedora lets wheel do this
    without a password), then reboot;
  - booted on Skeuopear, previous deployment gone -> `rpm-ostree rebase <recorded origin>` (needs the admin password);
  - not on Skeuopear and nothing staged -> nothing to do.
--no-prompt: refuse (exit 4) instead of running an rpm-ostree action that polkit would answer with a password dialog
  (pkcheck, no interaction). --dry-run: print the decision and the command, change nothing.
Tests: SKEUOPEAR_STATUS_JSON=<file> replaces `rpm-ostree status --json`, SKEUOPEAR_STATE_DIR the state folder
  (tests/deploy/run.sh). Touches nothing but rpm-ostree and its own state file.
"""
import json, os, shlex, subprocess, sys, time

DEFAULT_IMAGE = 'ghcr.io/iamthecomma/skeuopear:testing'
TRANSPORT = 'ostree-unverified-registry:'
STATE_DIR = os.environ.get('SKEUOPEAR_STATE_DIR') or os.path.join(
    os.environ.get('XDG_STATE_HOME') or os.path.expanduser('~/.local/state'), 'skeuopear')
STATE = os.path.join(STATE_DIR, 'pre-install.json')
KEEP = ('id', 'osname', 'origin', 'container-image-reference', 'checksum', 'version', 'base-checksum',
        'requested-packages', 'requested-local-packages', 'requested-base-removals', 'requested-base-local-replacements')


def die(msg, code=1):
    print('skeuopear: ' + msg, file=sys.stderr)
    sys.exit(code)


def status():
    f = os.environ.get('SKEUOPEAR_STATUS_JSON')
    if f:
        with open(f) as fh:
            return json.load(fh)
    try:
        out = subprocess.run(['rpm-ostree', 'status', '--json'], check=True, capture_output=True, text=True).stdout
    except FileNotFoundError:
        die('rpm-ostree not found: this is not a Fedora Atomic (ostree) system')
    except subprocess.CalledProcessError as e:
        die('rpm-ostree status failed: ' + e.stderr.strip())
    return json.loads(out)


def is_skeuopear(d):
    ref = d.get('container-image-reference') or ''
    return '/skeuopear' in ref


def parts(st):
    deps = st.get('deployments') or []
    booted = next((d for d in deps if d.get('booted')), None)
    staged = next((d for d in deps if d.get('staged')), None)
    # rollback = first deployment that is neither booted nor staged (rpm-ostree lists newest first)
    rollback = next((d for d in deps if not d.get('booted') and not d.get('staged')), None)
    if booted is None:
        die('no booted deployment in rpm-ostree status')
    return booted, staged, rollback


def polkit_needs_password(action):
    """True when polkit would ask for a password for this action (pkcheck exit 2), False when allowed outright."""
    if os.environ.get('SKEUOPEAR_STATUS_JSON'):
        return os.environ.get('SKEUOPEAR_TEST_AUTH', '') == 'password' and action != 'cleanup' and action != 'rollback'
    try:
        r = subprocess.run(['pkcheck', '--action-id', 'org.projectatomic.rpmostree1.' + action,
                            '--process', str(os.getpid())], capture_output=True)
    except FileNotFoundError:
        return True
    return r.returncode != 0


def run(cmd, opt, action):
    print('$ ' + ' '.join(shlex.quote(c) for c in cmd))
    if opt['dry']:
        return
    if opt['no_prompt'] and polkit_needs_password(action):
        die('"%s" would open a password dialog here (polkit action rpmostree1.%s); refused (--no-prompt).'
            ' Run it without --no-prompt at the machine, or allow the action in polkit.' % (' '.join(cmd), action), 4)
    r = subprocess.run(cmd)
    if r.returncode:
        die('%s failed (exit %d)' % (cmd[0] + ' ' + cmd[1], r.returncode), r.returncode)


def reboot(opt):
    if opt['reboot']:
        run(['systemctl', 'reboot'], dict(opt, no_prompt=False), 'none')
    else:
        print('Reboot to use it:  systemctl reboot')


def resolve(image, follow):
    if '@sha256:' in image or follow:
        return image
    if os.environ.get('SKEUOPEAR_STATUS_JSON'):
        return image.rsplit(':', 1)[0] + '@sha256:' + '0' * 64  # tests: no network
    try:
        r = subprocess.run(['skopeo', 'inspect', '--format', '{{.Digest}}', 'docker://' + image],
                           capture_output=True, text=True, timeout=120)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        die('cannot resolve %s to a digest (skopeo missing or timed out); pass --image REF@sha256:... or --follow' % image)
    dig = r.stdout.strip()
    if r.returncode or not dig.startswith('sha256:'):
        die('cannot resolve %s to a digest: %s' % (image, r.stderr.strip()))
    name = image.rsplit(':', 1)[0] if ':' in image.rsplit('/', 1)[-1] else image
    return name + '@' + dig


def fallback_origin(rec):
    """Recorded origin to rebase back to. An ostree `remote:ref` origin whose remote is not configured here (Kinoite
    installs from the ISO often have no `fedora` remote; seen on the 2015, INST2 2026-12-18) cannot be pulled: use
    Fedora's own Kinoite container image of the same release instead (the documented rebase target)."""
    back = rec.get('origin') or rec['container-image-reference']
    if back.startswith('ostree-') or ':' not in back:
        return back
    remote = back.split(':', 1)[0]
    if os.environ.get('SKEUOPEAR_STATUS_JSON'):
        known = os.environ.get('SKEUOPEAR_OSTREE_REMOTES', '').split()
    else:
        r = subprocess.run(['ostree', 'remote', 'list'], capture_output=True, text=True)
        known = r.stdout.split()
    if remote in known:
        return back
    major = (rec.get('version') or '').split('.', 1)[0] or back.split('/')[1]
    alt = TRANSPORT + 'quay.io/fedora/fedora-kinoite:' + major
    print('Note: ostree remote "%s" is not configured on this machine; using %s instead of %s.' % (remote, alt, back))
    return alt


def install(opt):
    st = status()
    if (st.get('transaction') or None) not in (None, []):
        die('rpm-ostree is busy (a transaction runs); try again when `rpm-ostree status` says State: idle')
    booted, staged, _ = parts(st)
    target = TRANSPORT + resolve(opt['image'], opt['follow'])
    if is_skeuopear(booted) and booted.get('container-image-reference') == target and not staged:
        print('Skeuopear is already installed and booted: ' + target)
        return
    if not is_skeuopear(booted):
        rec = {k: booted.get(k) for k in KEEP if booted.get(k) is not None}
        rec['recorded'] = time.strftime('%Y-%m-%dT%H:%M:%S%z')
        print('Recording the current system for revert: %s (%s)' % (
            rec.get('origin') or rec.get('container-image-reference'), rec['checksum'][:12]))
        if not opt['dry']:
            os.makedirs(STATE_DIR, exist_ok=True)
            tmp = STATE + '.tmp'
            with open(tmp, 'w') as fh:
                json.dump(rec, fh, indent=1)
            os.replace(tmp, STATE)
    elif not os.path.exists(STATE):
        print('Note: already on Skeuopear and no record of the original system (%s); revert will use rollback.' % STATE)
    if staged:
        print('Note: replaces the staged deployment %s' % (staged.get('container-image-reference') or staged.get('origin')))
    run(['rpm-ostree', 'rebase', target], opt, 'rebase')
    reboot(opt)


def revert(opt):
    st = status()
    if (st.get('transaction') or None) not in (None, []):
        die('rpm-ostree is busy (a transaction runs); try again when `rpm-ostree status` says State: idle')
    booted, staged, rollback = parts(st)
    rec = None
    if os.path.exists(STATE):
        with open(STATE) as fh:
            rec = json.load(fh)
    if not is_skeuopear(booted):
        if staged and is_skeuopear(staged):
            print('Skeuopear is staged but not booted yet: cancelling the pending install.')
            run(['rpm-ostree', 'cleanup', '-p'], opt, 'cleanup')
            print('Done: the next boot stays on the current system.')
        else:
            print('Not on Skeuopear and nothing staged: nothing to revert.')
        return
    first = (st.get('deployments') or [None])[0]
    if first is not None and not first.get('booted') and not first.get('staged') and not is_skeuopear(first):
        # a rollback already ran (no reboot yet): the original is the next boot's default; another rollback would undo it
        print('Already reverted: the next boot starts %s (%s). Reboot to use it.' % (
            first.get('origin') or first.get('container-image-reference'), (first.get('checksum') or '')[:12]))
        return
    if staged:
        print('Dropping the staged deployment first (%s).' % (staged.get('container-image-reference') or staged.get('origin')))
        run(['rpm-ostree', 'cleanup', '-p'], opt, 'cleanup')
    want = rec and rec.get('checksum')
    if rollback and not is_skeuopear(rollback) and (not want or rollback.get('checksum') == want):
        print('Going back to the previous deployment %s (%s).' % (
            rollback.get('origin') or rollback.get('container-image-reference'), rollback['checksum'][:12]))
        run(['rpm-ostree', 'rollback'], opt, 'rollback')
    elif rec and (rec.get('origin') or rec.get('container-image-reference')):
        back = fallback_origin(rec)
        print('The previous deployment is no longer on disk: rebasing back to the recorded origin %s.' % back)
        print('  (layered packages and removals carry over: %s)' % ', '.join(rec.get('requested-packages') or []))
        run(['rpm-ostree', 'rebase', back], opt, 'rebase')
    else:
        die('booted on Skeuopear, no non-Skeuopear deployment on disk and no record in %s: rebase by hand,'
            ' e.g. rpm-ostree rebase fedora:fedora/45/x86_64/kinoite' % STATE)
    reboot(opt)


def main(argv):
    if not argv or argv[0] not in ('install', 'revert') or '-h' in argv or '--help' in argv:
        print(__doc__)
        sys.exit(0 if ('-h' in argv or '--help' in argv) else 2)
    opt = dict(image=DEFAULT_IMAGE, follow=False, reboot=False, no_prompt=False, dry=False)
    a = argv[1:]
    i = 0
    while i < len(a):
        x = a[i]
        if x == '--image' and argv[0] == 'install' and i + 1 < len(a):
            opt['image'] = a[i + 1]
            i += 2
            continue
        key = {'--follow': 'follow', '--reboot': 'reboot', '--no-prompt': 'no_prompt', '--dry-run': 'dry'}.get(x)
        if not key or (key == 'follow' and argv[0] != 'install'):
            die('unknown option %s (see --help)' % x, 2)
        opt[key] = True
        i += 1
    if opt['image'].startswith(TRANSPORT):
        opt['image'] = opt['image'][len(TRANSPORT):]
    (install if argv[0] == 'install' else revert)(opt)


if __name__ == '__main__':
    main(sys.argv[1:])
