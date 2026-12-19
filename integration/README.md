# Integration layer

App-family recipes as data (detect, defaults, tests) + watcher for apps installed later; browser/Electron system title bar via defaults/policies; Flatpak extension of the style per KDE runtime.

Ladder rung: 1 (0 stock setting · 1 data read by a stock engine · 2 our plugin on a public API · 3 our own program).

## Firefox: our frame, tabs under it (AUD2 R2-11/sozinho.1, INTEG1 2026-12-18)
`image/rootfs/etc/firefox/policies/policies.json`: enterprise policy `Preferences` → `browser.tabs.inTitlebar = 0`
with `"Status": "default"`: Firefox asks KWin for a server-side frame (ours, with the beads) and draws its tab strip
below it. Default, not locked: Customize Toolbar → "Title Bar" still switches back. `/etc/firefox/policies/` is
Firefox's system policy folder on Linux (Fedora's build has it, `SysConfD`); no Firefox file is touched.
Survives updates: a Firefox RPM update never writes /etc/firefox/policies; an image update replaces the file only if
the user did not edit it (ostree's /etc merge). Lab: R1K2 #5 (fresh profile: our frame, tabs under it).

## Brave (Flatpak, his choice R2-11/brave): nothing shipped
Chromium has no policy for "Use system title bar and borders" (it is the profile pref `browser.custom_chrome_frame`);
the Flatpak cannot read host `initial_preferences`. In Brave: Settings → Appearance → "Use system title bar and borders".

## Flatpak KDE apps (AUD2 R2-11/sozinho.3): not yet
Mechanism checked (INTEG1): an unmaintained extension `org.fedoraproject.KDE6Style.Skeuopear//f45` /
`org.kde.KStyle.Skeuopear//6.11` (folder with `styles/skeuopear.so`, symlinked into an installation's `extension/`)
is mounted into the app at `/usr/share/runtime/lib/plugins/styles/` (Gwenview f45). Blocker: the image's plugin is built
against Fedora's Qt 6.12.1, both runtimes run Qt 6.11.x, and Qt refuses a plugin built for a newer Qt ("Available
styles: Union, Breeze, Windows, Fusion"). Needs a build per runtime SDK (CI flatpak-builder on org.kde.Sdk//6.11 and
Fedora's KDE6Sdk f45), shipped under /usr and linked into `/var/lib/flatpak/extension/` by a tmpfiles.d rule.

Status: Firefox policy shipped; GTK layer in `gtk/` (titlebuttons); Flatpak style pending (above).
