# Mac Features (FEAT1, 2026-12-18)

`skeuopear-features` (menu/Launchpad: "Mac Features", `org.skeuopear.features.desktop`; also the Dock's own menu): every
Skeuopear switch in one window, the approved layout C (pack R2-10 "formato": section list + page, "Back to Defaults"
under the list). C++ Qt Widgets drawn by the Skeuopear style; the on/off switch is drawn here (no stock widget has one).

Ladder rung 3 (our own program) on public APIs only: it reads and writes `~/.config/skeuopearrc` through KConfig
(`KConfig::Notify` + a file watch, so it shows changes made elsewhere live: Principle 6). Defaults: `/etc/xdg/skeuopearrc`
(fragments `*/data/xdg/skeuopearrc`); Back to Defaults deletes the user's lines (`revertToDefault`), so an image update's
new defaults apply.

| Section | Key in skeuopearrc | Who follows it (live) |
|---|---|---|
| Status | — (revision; `~/.local/state/skeuopear/ci-status` from ci-watch; `rpm-ostree status --json`) | FEAT2 (`src/imagestatus.*`): red dot on the row + window icon and a notice only when the newest image failed (live file watch); "Use the Previous Image…" = `rpm-ostree rollback` (Fedora's polkit rule: local wheel user, no password), names the target first, restart = KDE's own prompt |
| Keyboard | `[Keys] MacKeys` | skeuopear-keys daemon (file watch), style labels |
| Scrolling | `[Scrolling] Momentum`, `Bounce`; `[Input] WheelNeedsFocus` | style / Qt Quick scroll (apps started after) |
| Trackpad | `[Gestures] MissionControlFingers` (popup 3\|4; absent = old `ThreeFingerOverview`), `PinchLaunchpad`, `SpacesRubberBand` | skeuopear_missioncontrol effect + KWin script / skeuopear_spaces (each gesture start) |
| Windows | `[Frame] TopCornerRadius`, `BottomCornerRadius` (0–24, missing = recipe's 4); `[Motion] ReduceMotion` | frame plugin (~0.1 s); motion-sync via skeuopear-motion.path |
| Dock | `[Dock] Position` = left\|right (never bottom) | macdock (KConfigWatcher; same key as its menu "Position on Screen") |
| Experiments | `[Experiments] FoldClose`, `SheetDialogs` (off) | experiments-sync via skeuopear-motion.path → kwinrc [Plugins] + KWin D-Bus |

ONE file: older keys move in once per account (`/usr/libexec/skeuopear/settings-migrate`, run by kconf_update
`skeuopear-settings.upd` and by experiments-sync; marker `[Migration] Settings=1`): macdockrc `[General] edge`, the user's
kwinrc `skeuopear_fold/liftEnabled`. Left out on purpose: the Dock's launchers/Launchpad arrangement (contents) and
skeuopear-tilerrc (per-desktop state keyed by desktop ids). KinoTime backs up all of `~/.config`.

Tests: CI check 14 (`tests/settings_migrate.sh`: kconf_update with old rc files, every section renders offscreen);
nested `shell/tests/nested/go.sh shell/tests/nested/steps/feat1.sh OUT` (clicks every switch, Dock side live, Dock menu,
drop gap; `SKEUOPEAR_FEATURES_DUMP=1` prints control positions).

Image failure (FEAT2, pack R2-10 sozinho.1/.2/.6): ci-watch (user timer, 30 min) also leaves a lasting panel notice when the
build turns red, its button opens `--section status`; the phone ping (KDE Connect) is unchanged. CI check 15
(`tests/features_status.sh`: fake status file + stub rpm-ostree via `SKEUOPEAR_RPMOSTREE`, so nothing rolls back).
