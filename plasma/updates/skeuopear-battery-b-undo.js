// NOT INSTALLED since BOOT1 (2026-12-18): as a Plasma update script its widget remove() hangs the panel at login;
// existing accounts get this from /usr/libexec/skeuopear/pre-shell-layout (before plasmashell starts). Reference logic only.
// Skeuopear: battery B reverted (user 2026-12-18, comment c261218035254b295). Plasma runs this update script once per
// account: removes the top-bar battery widget org.skeuopear.battery (no longer shipped) and shows Plasma's own Power and
// Battery applet in the tray again ("Always shown"). Same JS as plasma/battery-b-undo.sh; a 2nd run changes nothing.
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
