# Delete helper

Background delete: never waits, survives the file manager closing, quiet on success, notification only on failure. Upstream KIO proposal in parallel.

Ladder rung: 3 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

Status: prototype, built and tested (R1I3; re-run by RVC 2026-12-15: `tests/run.sh` 11/11 pass) — `skeuopear-delete` daemon + client (src/), D-Bus/systemd/service-menu/notifyrc files (data/), test `tests/run.sh` (run inside `dbus-run-session` with throwaway HOME/XDG_*).
