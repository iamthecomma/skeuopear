# kickoff-bridge — "Keep in Dock" in the Application Launcher (KEEP1, 2026-12-18)

**Why.** The user: "I still have no add to dock button when right clicking an app." Kickoff (Plasma 6.8 kicker) has no
public hook for its app menu. Its only Dock-like item is "Pin to Task Manager" (`applets/kicker/actionlist.cpp`
`createAddLauncherActionList`), shown when Kickoff's own panel holds an applet whose id is one of kicker's known task
managers (`org.kde.plasma.taskmanager`, `icontasks`, `expandingiconstaskmanager`), that applet has `supportsLaunchers`
and `hasLauncher(url)` is false. Choosing it calls the applet's `addLauncher(url)`.

**How.** Plasma 6 ships no applet with the id `org.kde.plasma.expandingiconstaskmanager`, so this package carries it:
an invisible (0-wide) applet that answers kicker with the Dock's D-Bus (`org.skeuopear.macdock /Launchpad`
`keepInDock`, `dockApps`, signal `dockAppsChanged`). Nothing of KDE is patched or copied; a Plasma update keeps working
as long as kicker keeps that id list (re-check on a major Plasma update: `ContainmentInterface::m_knownTaskManagers`).

| Part | File | Installed to |
|---|---|---|
| applet | `metadata.json`, `contents/ui/main.qml` | `/usr/share/plasma/plasmoids/org.kde.plasma.expandingiconstaskmanager/` |
| words | `libkicker.po` ("Pin to Task Manager" → "Keep in Dock") | `/usr/share/locale/en_US@skeuopear/LC_MESSAGES/libkicker.mo` |
| language | `skeuopear-kicker-words.conf` (plasmashell drop-in) | `/usr/lib/systemd/user/plasma-plasmashell.service.d/` |
| new accounts | `generators/theme/parts/lnf.py` (right after Kickoff) | global theme layout |
| existing accounts | step `keep-in-dock` of `image/rootfs/usr/libexec/skeuopear/pre-shell-layout` | ExecStartPre, before plasmashell |

**Words.** KI18n never looks up a catalog for `en_US` itself, so the catalog lives under `en_US@skeuopear` and the
drop-in puts that first in `LANGUAGE` — only when the session is English or unset (`LANG`/`LC_*`/`LANGUAGE` = C, POSIX,
en, en_US…). Any other language is left alone and shows Plasma's own translation of "Pin to Task Manager" (a pt_BR
session stays Portuguese; checked by `tests/components_check.py`). Every other string falls back to `en_US`.

**Not an update script.** Existing accounts get the applet from the pre-shell-layout tool, never from
`contents/updates/*.js`: BOOT1 proved a script that edits panel applets during plasmashell's start can leave the panel
never ready (no menu bar, no desktop icons).

**Limits.** Kicker shows no item at all when `hasLauncher` is true, so Kickoff can't offer "Remove from Dock" (the
Dock's own menu, Launchpad and Dolphin can). The item is "Keep in Dock" in English sessions only.

**Test.** `NESTED_PART=plasma shell/tests/nested/go.sh shell/tests/nested/steps/keep1.sh OUT` (nested KWin + plasmashell).
