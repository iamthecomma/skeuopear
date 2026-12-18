# BOOT1/BOOT2 repro: no menu bar + no desktop icons at the first login after an update (2026-12-18)
One login of a COPY of this account's Plasma config in a private D-Bus + nested `kwin_wayland --virtual` (never the live
session; take the `nested` lease first). Runs write `r-NAME/` next to the scripts: copy them to a scratch dir first.
- `UPD=1 ./run1.sh NAME ok` — config as before 12:06 (stock clock, the Skeuopear update scripts not yet performed), with
  the update scripts installed in /usr/share (run2 e7a20fe and older) -> `panel=NO`, desktop_ready_check both FAIL.
- `FIXHELPER=<pre-shell-layout> XSCRIPT=none UPD=1 ./run1.sh NAME ok` — the fix: no update scripts, the tool before the
  shell -> `panel=yes`, both checks ok. `READYCHECK=tests/deploy/desktop_ready_check.py` runs the image's check inside.
- `proof.sh` — 6 fixed + 3 old runs (BOOT2 result: 6/6 pass, 3/3 fail).
Mechanism: plasma/README.md "Never ship Plasma update scripts that remove widgets".
