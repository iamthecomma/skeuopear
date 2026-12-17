#!/bin/bash
# Undo the top-bar battery B (R3G) for the CURRENT user, in their running Plasma session:
#   - removes Skeuopear's battery widget (org.skeuopear.battery) from every panel;
#   - shows Plasma's own Power and Battery icon in the system tray again: out of the tray's hiddenItems, into shownItems
#     ("Always shown"; Plasma's default "Shown when relevant" tucks it under the tray arrow on AC at full charge or at
#     the charge limit, seen in the nested test on the 9,2 at 41 % with a charge limit).
# Nothing system-wide changes and no Plasma file is edited: battery B never modified the stock applet, it only hid it in
# the new-user layout. Safe to run twice (the second run reports 0 / 0).
# The battery-* status icons belong to the Skeuopear icon THEME; picking another icon theme in System Settings brings
# back that theme's battery icons (and every other icon of it).
# Same by hand: right-click the battery in the top bar -> Remove; then right-click the tray arrow -> Configure System
# Tray -> Entries -> Power and Battery -> "Always shown".
# Checked in CI by tests/battery_bar.sh (check 8): widget gone, stock battery always shown, 2nd run changes nothing.
set -eu
read -r -d '' JS <<'EOF' || true
var removed = 0, shown = 0;
function list(t, key) { var v = t.readConfig(key, []); return typeof v === "string" ? (v ? v.split(",") : []) : v; }
panels().forEach(function (p) {
  p.widgets("org.skeuopear.battery").forEach(function (w) { w.remove(); removed++; });
  p.widgets("org.kde.plasma.systemtray").forEach(function (t) {
    t.currentConfigGroup = ["General"];
    var h = list(t, "hiddenItems"), s = list(t, "shownItems"), B = "org.kde.plasma.battery";
    if (h.indexOf(B) < 0 && s.indexOf(B) >= 0) return;
    t.writeConfig("hiddenItems", h.filter(function (i) { return i !== B; }));
    if (s.indexOf(B) < 0) t.writeConfig("shownItems", s.concat([B]));
    t.reloadConfig(); shown++;
  });
});
print("battery B undo: removed " + removed + " widget(s), stock battery set to always shown in " + shown + " tray(s)");
EOF
gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell \
  --method org.kde.PlasmaShell.evaluateScript "$JS" | sed -e "s/^('//" -e "s/',)$//" -e 's/\\n$//'
