#!/usr/bin/env python3
"""Fresh-user check: a brand-new account (empty ~/.config) reads every default the image declares.
Purpose: proves the look ships as system defaults (/etc/xdg) and not as files copied into homes.
  Run as root inside the image: creates user 'skeutest', reads each key of /usr/share/skeuopear/defaults.json with
  kreadconfig6 as that user. Also fails when /etc/skel carries KDE config (it would shadow /etc/xdg).
  Session (R2L): the default global theme's desktop layout (top bar only, plain desktop, marker), the Dock / desktop
  icons / Spotlight user units enabled for plasma-workspace.target, and their gate (skeuopear-shell active): closed for
  a new user before the layout ran, open after the marker, closed again when the user picked another global theme.
"""
import json, subprocess, sys
from pathlib import Path

USER = "skeutest"
man = json.loads(Path("/usr/share/skeuopear/defaults.json").read_text())
if subprocess.run(["id", USER], capture_output=True).returncode:
    subprocess.run(["useradd", "-m", USER], check=True)
home = Path(f"/home/{USER}") if Path(f"/home/{USER}").exists() else Path(f"/var/home/{USER}")
bad, n = [], 0
skel = [p for p in Path("/etc/skel").rglob("*") if p.is_file() and p.name in man["defaults"]]
if skel:
    bad.append(f"/etc/skel has KDE config: {[str(p) for p in skel]}")
cfg = home / ".config"
seeded = sorted(str(q.relative_to(home)) for q in cfg.rglob("*") if q.is_file()) if cfg.exists() else []
shadow = [q for q in seeded if Path(q).name in man["defaults"]]
if shadow:   # a file a new user starts with that has the same name as one we default would hide /etc/xdg keys
    bad.append(f"new user's home already has {shadow} (from /etc/skel): it shadows /etc/xdg")
for fname, groups in man["defaults"].items():
    for group, keys in groups.items():
        gargs = []
        for g in group.split("]["):
            gargs += ["--group", g]
        for key, want in keys.items():
            n += 1
            got = subprocess.run(["runuser", "-u", USER, "--", "kreadconfig6", "--file", fname, *gargs, "--key", key],
                                 capture_output=True, text=True).stdout.strip()
            if got != want:
                bad.append(f"{fname} [{group}] {key}: want {want!r}, got {got!r}")
for rel in man["files"]:
    if not (Path("/usr/share") / rel).exists():
        bad.append(f"/usr/share/{rel} missing")
LNF = Path("/usr/share/plasma/look-and-feel/Skeuopear")
APPLETS = [Path("/usr/lib64/qt6/plugins/plasma/applets"), Path("/usr/share/plasma/plasmoids")]
UNITS = {"skeuopear-dock.service": "/usr/bin/macdock", "skeuopear-desktop.service": "/usr/bin/skeuopear-desktop",
         "skeuopear-search.service": "/usr/bin/skeuopear-search"}
session = {}


def as_user(*cmd):
    return subprocess.run(["runuser", "-u", USER, "--", "env", f"HOME={home}", *cmd], capture_output=True, text=True)


js = LNF / "contents/layouts/org.kde.plasma.desktop-layout.js"
if not js.is_file():
    bad.append(f"{js} missing")
else:
    t = js.read_text()
    panels = t.count("new Panel")
    widgets = __import__("re").findall(r'addWidget\("([^"]+)"\)', t)
    missing = [w for w in widgets if not any((d / f"{w}.so").exists() or (d / w).is_dir() for d in APPLETS)]
    session["layout"] = {"panels": panels, "widgets": widgets, "missing_widgets": missing}
    if panels != 1 or 'location = "top"' not in t or "bottom" in t:
        bad.append(f"layout: want exactly one panel, at the top (panels={panels})")
    if missing:
        bad.append(f"layout: widgets not in the image: {missing}")
    if 'ConfigFile("skeuopearrc", "Shell")' not in t:
        bad.append("layout: does not write the skeuopearrc [Shell] marker")
lnf_defaults = (LNF / "contents/defaults").read_text() if (LNF / "contents/defaults").is_file() else ""
if "[Desktop][org.kde.plasma.desktop]\nContainment=org.kde.desktopcontainment" not in lnf_defaults:
    bad.append("global theme defaults: desktop containment is not the plain one (folder view would draw a 2nd set of icons)")
for p in ("contents/splash/Splash.qml", "contents/splash/images/pear.svg", "metadata.json"):
    if not (LNF / p).is_file():
        bad.append(f"{LNF / p} missing")
for u, exe in UNITS.items():
    f = Path("/usr/lib/systemd/user") / u
    link = Path("/usr/lib/systemd/user/plasma-workspace.target.wants") / u
    ok = f.is_file() and link.resolve() == f.resolve() and Path(exe).is_file()
    text = f.read_text() if f.is_file() else ""
    if not ok or f"ExecStart={exe}" not in text or "ExecCondition=/usr/bin/skeuopear-shell active" not in text:
        bad.append(f"unit {u}: file/enable link/binary/ExecCondition wrong")
    session.setdefault("units", {})[u] = ok
gate = {}
# the gate test writes into the account; restore its files byte for byte afterwards (kwriteconfig6 --delete would leave
# a "[$d]" marker that HIDES the /etc/xdg default: the next checks in this container would see no global theme)
saved = {n: (cfg / n).read_bytes() if (cfg / n).exists() else None for n in ("kdeglobals", "skeuopearrc")}
gate["new_user_before_layout"] = as_user("skeuopear-shell", "active").returncode
as_user("kwriteconfig6", "--file", "skeuopearrc", "--group", "Shell", "--key", "Layout", "skeuopear")
gate["after_layout_marker"] = as_user("skeuopear-shell", "active").returncode
as_user("kwriteconfig6", "--file", "kdeglobals", "--group", "KDE", "--key", "LookAndFeelPackage", "org.kde.breezedark.desktop")
gate["other_global_theme"] = as_user("skeuopear-shell", "active").returncode
for n, b in saved.items():
    (cfg / n).unlink(missing_ok=True) if b is None else (cfg / n).write_bytes(b)
session["gate_exit_codes"] = gate
if gate != {"new_user_before_layout": 1, "after_layout_marker": 0, "other_global_theme": 1}:
    bad.append(f"skeuopear-shell gate wrong: {gate} (want 1, 0, 1)")
print(json.dumps({"session": session, "new_user_config_files": seeded, "keys_checked": n, "files_checked": len(man["files"]), "problems": bad}, indent=1))
sys.exit(1 if bad else 0)
