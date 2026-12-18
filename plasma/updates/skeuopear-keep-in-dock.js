// Skeuopear: "Keep in Dock" in the Application Launcher's right-click menu (KEEP1 2026-12-18). Kickoff offers it only
// when a task-manager applet sits in its own panel; ours is invisible and calls the Dock (shell/dock/kickoff-bridge).
// Plasma runs this update script once per EXISTING account at plasmashell's next start (new accounts get it from the
// global theme's layout, generators/theme/parts/lnf.py). Only Skeuopear's own layout is touched (skeuopearrc [Shell]
// Layout=skeuopear), only panels holding Kickoff, and it goes right after Kickoff (AppletOrder). A 2nd run changes nothing.
var mark = ConfigFile("skeuopearrc", "Shell");
var added = 0;
if (mark.readEntry("Layout") === "skeuopear") {
  panels().forEach(function (p) {
    var menus = p.widgets("org.kde.plasma.kickoff");
    if (!menus.length || p.widgets("org.kde.plasma.expandingiconstaskmanager").length) return;
    var w = p.addWidget("org.kde.plasma.expandingiconstaskmanager");
    p.currentConfigGroup = ["General"];
    var order = String(p.readConfig("AppletOrder", "")).split(";").filter(function (x) { return x !== ""; });
    order = order.filter(function (x) { return x !== String(w.id); });
    var i = order.indexOf(String(menus[0].id));
    if (i >= 0) order.splice(i + 1, 0, String(w.id));
    else order.push(String(w.id));
    p.writeConfig("AppletOrder", order.join(";"));
    p.reloadConfig();
    added++;
  });
}
print("skeuopear keep-in-dock: bridge added to " + added + " panel(s)");
