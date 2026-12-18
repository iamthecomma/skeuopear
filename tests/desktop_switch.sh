#!/bin/bash
# Check 12 (BUGS P2-4, DUP1): an EXISTING user whose desktop is Folder View (org.kde.plasma.folder, which draws desktop
# icons) gets icons once after switching to Skeuopear. Runs skeuopear-shell (the image's own, or $1) on a made-up
# appletsrc in a throwaway XDG_CONFIG_HOME; systemctl is a stub on PATH that logs what would start/stop (no user bus here).
# Checks: the desktop-icons gate is closed while Folder View is the desktop; `on` switches the desktop containment to
# org.kde.desktopcontainment, leaves panels and a Folder View WIDGET alone, records it, says "log out", and does not
# start skeuopear-desktop in this session; `status` reports it; the gate opens after the switch; `off` restores Folder
# View; a fresh user (no appletsrc) gets every unit started. Not checked here: a live plasmashell's own save keeping the
# switched key (KConfig writes back only keys it changed; real-session check = BUGS P2-4 note).
set -u
SHELL_BIN=${1:-/usr/bin/skeuopear-shell}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
export XDG_CONFIG_HOME=$T/config HOME=$T/home; mkdir -p "$XDG_CONFIG_HOME" "$HOME" "$T/bin"
cat > "$T/bin/systemctl" <<STUB
#!/bin/sh
echo "\$*" >> "$T/systemctl.log"; [ "\$2" = is-active ] && echo inactive; exit 0
STUB
chmod +x "$T/bin/systemctl"; export PATH=$T/bin:$PATH
bad=0; ok() { echo "ok   $1"; }; no() { echo "FAIL $1"; bad=1; }
rc=$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc
plugin() { kreadconfig6 --file plasma-org.kde.plasma.desktop-appletsrc --group Containments --group "$1" ${2:+--group Applets --group "$2"} --key plugin; }
kwriteconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage Skeuopear
cat > "$rc" <<'RC'
[ActionPlugins][0]
RightButton;NoModifier=org.kde.contextmenu

[Containments][1]
activityId=6f0c2a52-0000-4000-8000-000000000001
formfactor=0
immutability=1
lastScreen=0
location=0
plugin=org.kde.plasma.folder
wallpaperplugin=org.kde.image

[Containments][1][General]
positions={"1920x1080":["1","3"]}

[Containments][2]
activityId=
formfactor=2
immutability=1
lastScreen=0
location=4
plugin=org.kde.panel
wallpaperplugin=org.kde.image

[Containments][2][Applets][3]
immutability=1
plugin=org.kde.plasma.folder
RC

# 1 gate before: marker set by hand, Folder View desktop -> desktop icons must not start; the other pieces may
kwriteconfig6 --file skeuopearrc --group Shell --key Layout skeuopear
"$SHELL_BIN" active --desktop 2>/dev/null && no "gate open next to Folder View" || ok "gate closed next to Folder View"
"$SHELL_BIN" active && ok "Dock/Spotlight gate still open" || no "plain gate closed"
kwriteconfig6 --file skeuopearrc --group Shell --key Layout --delete
"$SHELL_BIN" status | tee "$T/status0.json" | grep -q '"1": "org.kde.plasma.folder"' && ok "status lists Folder View desktop" || no "status: $(cat "$T/status0.json")"

# 2 on
out=$("$SHELL_BIN" on); echo "on: $out"
[ "$(plugin 1)" = org.kde.desktopcontainment ] && ok "desktop containment -> org.kde.desktopcontainment" || no "desktop plugin = $(plugin 1)"
[ "$(plugin 2)" = org.kde.panel ] && ok "panel untouched" || no "panel plugin = $(plugin 2)"
[ "$(plugin 2 3)" = org.kde.plasma.folder ] && ok "Folder View widget on the panel untouched" || no "widget plugin = $(plugin 2 3)"
[ "$(kreadconfig6 --file skeuopearrc --group Shell --key FolderViewDesktops)" = 1 ] && ok "switch recorded" || no "FolderViewDesktops not recorded"
echo "$out" | grep -qi "log out" && ok "says log out and back in" || no "no log-out hint"
grep -q '^--user start' "$T/systemctl.log" && ! grep '^--user start' "$T/systemctl.log" | grep -q skeuopear-desktop \
  && ok "this session: Dock/Spotlight started, desktop icons not (Plasma still shows Folder View)" || no "starts: $(cat "$T/systemctl.log")"
grep -q 'positions=' "$rc" && grep -q 'wallpaperplugin=org.kde.image' "$rc" && ok "rest of the containment kept" || no "containment config lost"
"$SHELL_BIN" active --desktop && ok "gate open after the switch (next login)" || no "gate still closed after on"
"$SHELL_BIN" status | grep -q '"desktop_icons": "skeuopear-desktop"' && ok "status: icons = skeuopear-desktop" || no "status after on"

# 3 off restores Folder View
"$SHELL_BIN" off >/dev/null
[ "$(plugin 1)" = org.kde.plasma.folder ] && ok "off: Folder View restored" || no "off: plugin = $(plugin 1)"
[ -z "$(kreadconfig6 --file skeuopearrc --group Shell --key FolderViewDesktops)" ] && ok "off: record cleared" || no "off: record left"

# 4 fresh user: no appletsrc -> nothing to switch, every piece starts
rm -f "$rc" "$T/systemctl.log"; out=$("$SHELL_BIN" on)
[ -z "$out" ] && grep '^--user start' "$T/systemctl.log" | grep -q skeuopear-desktop && ok "fresh user: all pieces started, no switch" || no "fresh user: '$out' $(cat "$T/systemctl.log")"
exit $bad
