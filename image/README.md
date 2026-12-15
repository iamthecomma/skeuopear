# System image

bootc `Containerfile` FROM Fedora Kinoite 45; everything ships as system defaults (`/usr/share`, `/etc/xdg`,
`environment.d`, policies), never written into `~/.config`. Rung: 1 (data) today; C++ parts join through `components.txt`.

| Stage | What |
|---|---|
| `data` | `generators/image_build.py` turns `design/tokens.json` into `/usr/share/...` + `/etc/xdg/...` (today: the colour scheme and its kdeglobals defaults) and `/usr/share/skeuopear/defaults.json` (what the fresh-user test expects) |
| `cxx` | builds each CMake folder listed in `components.txt` (deps: `build-deps.txt`); empty list = skipped |
| final | base + both outputs + `rootfs/` (ci-watch timer) + `bootc container lint` |

Build locally: `podman build -f image/Containerfile -t localhost/skeuopear:dev .` then `tests/run.sh localhost/skeuopear:dev`.

## Tags (ghcr.io/iamthecomma/skeuopear)
- `testing` (+ `testing-YYYYMMDD-sha7`): every green build of `main`, and the weekly rebuild on the newest Kinoite.
- `dev-<branch>`: green builds of other branches.
- `stable` (+ `stable-YYYYMMDD`): only by hand, Actions → **promote** (the user's OK). Dated tags stay for rollback.
- A Mac follows a tag with `bootc switch ghcr.io/iamthecomma/skeuopear:<tag>`; never done by a worker.

## Failure notice
- The run goes red (README badge). Macs run `skeuopear-ci-watch.timer` (in the image; before that, install by hand:
  copy `rootfs/usr/libexec/skeuopear/ci-watch` + the two units, `systemctl --user enable --now skeuopear-ci-watch.timer`):
  writes `~/.local/state/skeuopear/ci-status` (`status=passing|failing|unknown`) for the Mac Features badge, and pings
  every reachable KDE Connect phone once when main turns red (and once when green again). Off: `PHONE=0` in
  `~/.config/skeuopear/ci-watch.conf`.
- Optional, works away from home: repository secret `NTFY_TOPIC` (a random topic, subscribed in the ntfy app) → the
  workflow pushes through ntfy.sh. No secret is ever in the repository.
