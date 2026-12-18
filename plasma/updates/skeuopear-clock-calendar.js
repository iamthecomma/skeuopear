// NOT INSTALLED since BOOT1 (2026-12-18): as a Plasma update script its widget remove() hangs the panel at login;
// existing accounts get this from /usr/libexec/skeuopear/pre-shell-layout (before plasmashell starts). Reference logic only.
// Skeuopear: the top-bar clock becomes our org.skeuopear.clock (clock + SK3 B calendar with the Assistente's events,
// CAL1 2026-12-18). Plasma runs this update script once per EXISTING account at plasmashell's next start (new accounts
// get it from the global theme's layout, generators/theme/parts/lnf.py). Only Skeuopear's own layout is touched
// (skeuopearrc [Shell] Layout=skeuopear); the stock clock's place in the bar is kept (AppletOrder). A 2nd run changes nothing.
var mark = ConfigFile("skeuopearrc", "Shell");
var swapped = 0;
if (mark.readEntry("Layout") === "skeuopear") {
  panels().forEach(function (p) {
    if (p.widgets("org.skeuopear.clock").length) return;
    p.widgets("org.kde.plasma.digitalclock").forEach(function (old) {
      var oldId = String(old.id);
      var w = p.addWidget("org.skeuopear.clock");
      p.currentConfigGroup = ["General"];
      var order = String(p.readConfig("AppletOrder", "")).split(";").filter(function (x) { return x !== ""; });
      var i = order.indexOf(oldId);
      order = order.filter(function (x) { return x !== String(w.id); });
      if (i >= 0) order.splice(order.indexOf(oldId), 1, String(w.id));
      else order.push(String(w.id));
      p.writeConfig("AppletOrder", order.join(";"));
      old.remove();
      swapped++;
    });
    p.reloadConfig();
  });
}
print("skeuopear clock: " + swapped + " stock clock(s) replaced by org.skeuopear.clock");
