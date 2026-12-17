# System image

bootc `Containerfile` FROM Fedora Kinoite 45; everything ships as system defaults (`/usr/share`, `/etc/xdg`,
`environment.d`, policies), never written into `~/.config`.

| Stage | What |
|---|---|
| `build` (= the base image) | installs `build-deps.txt` on the base and **stops if that would change any package the base has** (a plugin built on a newer Qt/KF/KWin is refused by the one that loads it: R1D trap); builds each CMake folder in `components.txt` (frame, style, qtquick/scroll, shell dock/spotlight/desktop/delete-helper/keyremap), records the versions in `/usr/share/skeuopear/built-against.txt`; `generators/image_build.py` adds the theme data and every repo data file by rule (its docstring: `*/data/xdg/**` → `/etc/xdg`, colour schemes, Konsole, fontconfig, gen_dolphin, KWin effects/scripts) and writes `/usr/share/skeuopear/defaults.json` (what the fresh-user test checks); adds `rootfs/` |
| final | Kinoite base + `runtime-deps.txt` (python3-pyside6 for our Python apps), installed with the drift family locked at the base EVR (**stops if a package our plugins link would move**, or if PySide6 needs a newer Qt: says which) + ONE layer (the build output) + `bootc container lint` |

What a fresh user gets: Skeuopear frame (Mac button order), widget style + SkeuopearDark colours, Qt Quick style
(`environment.d`), Konsole profile, Dolphin settings/toolbar, the RUN 1 motion set (Genie, zoom, scale 90 %, slide
gap), GTK theme Breeze dark with our title-bar images for GTK 3 and GTK 4 (`skeuopear-gtk4-assets` user units).
Installed but off: tiler (R2-7t), keyremap service (keys list with the first install), lab effects fold/lift/spaces.
Built but not started: Dock, desktop, Spotlight (need the Plasma layout change, part `lnf`, not yet).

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
