# Tests

`tests/run.sh IMAGE [OUTDIR] [--update-golden]` runs every check inside the image, as a fresh user (CI runs it on every
build; locally: `tests/run.sh ghcr.io/iamthecomma/skeuopear:testing`). Exit = number of failed checks; OUTDIR/summary.txt.

1. `no_foreign_art.py` — every picture/font/sound in the repo is listed (path + sha256) in `art-allow.txt`; vendor-look
   names refused. New art: look at it, then `tests/no_foreign_art.py . --add FILE…`.
2. `fresh_user.py` — a new account with an empty `~/.config` reads every default in `/usr/share/skeuopear/defaults.json`
   (kreadconfig6); `/etc/skel` must not shadow them.
3. `gallery.py` — offscreen widget gallery (QPA offscreen + KDE platform theme) → `buttons/inputs/views.png`, compared
   with `golden/` (pixel differs when a channel moves > 8; a render fails above 0.2 % of pixels; diffs in OUTDIR).
   Goldens are made in the same image: `tests/run.sh IMAGE results --update-golden`, look, then commit.
4. `nested_kwin.sh` — `kwin_wayland --virtual` starts under the image defaults; reports the decoration it loaded;
   every `/usr/share/kwin/{effects,scripts}/skeuopear*` must load; a test window is screenshotted (`kwin/kwin.png`,
   for review, not compared yet).
