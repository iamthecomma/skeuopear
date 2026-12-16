#!/usr/bin/env python3
"""Fresh-user check: a brand-new account (empty ~/.config) reads every default the image declares.
Purpose: proves the look ships as system defaults (/etc/xdg) and not as files copied into homes.
  Run as root inside the image: creates user 'skeutest', reads each key of /usr/share/skeuopear/defaults.json with
  kreadconfig6 as that user. Also fails when /etc/skel carries KDE config (it would shadow /etc/xdg).
  With the repository mounted at /repo (tests/run.sh), the install RULES of generators/image_build.py are also checked
  from the repo side, so a rule that silently stops picking files up fails here instead of shrinking defaults.json:
  every */data/xdg INI key, style/data/fontconfig/*.conf (same bytes in /etc/fonts/conf.d and active for fontconfig),
  style/data/*.colors, style/data/konsole profiles/schemes, kwin/{effects,scripts} packages.
  Session (R2L): the default global theme's desktop layout (top bar only, plain desktop, marker), the Dock / desktop
  icons / Spotlight user units enabled for plasma-workspace.target, and their gate (skeuopear-shell active): closed for
  a new user before the layout ran, open after the marker, closed again when the user picked another global theme.
"""
import configparser, json, subprocess, sys
from pathlib import Path

USER = "skeutest"
man = json.loads(Path("/usr/share/skeuopear/defaults.json").read_text())
if subprocess.run(["id", USER], capture_output=True).returncode:
    subprocess.run(["useradd", "-m", USER], check=True)
home = Path(f"/home/{USER}") if Path(f"/home/{USER}").exists() else Path(f"/var/home/{USER}")
bad, n = [], 0


def read(fname: str, group: str, key: str) -> str:
    gargs = []
    for g in group.split("]["):
        gargs += ["--group", g]
    return subprocess.run(["runuser", "-u", USER, "--", "kreadconfig6", "--file", fname, *gargs, "--key", key],
                          capture_output=True, text=True).stdout.strip()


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
        for key, want in keys.items():
            n += 1
            got = read(fname, group, key)
            if got != want:
                bad.append(f"{fname} [{group}] {key}: want {want!r}, got {got!r}")
repo, rules = Path("/repo"), {}
if (repo / "generators/image_build.py").exists():
    def ini(f: Path) -> dict:
        cp = configparser.ConfigParser(interpolation=None, strict=False); cp.optionxform = str
        cp.read_string(f.read_text())
        return {g: dict(cp[g]) for g in cp.sections()}
    def has(rule: str, src: Path, dst: Path, same: bool = True) -> None:
        rules[rule] = rules.get(rule, 0) + 1
        if not dst.exists():
            bad.append(f"rule {rule}: {src.relative_to(repo)} -> {dst} missing")
        elif same and dst.is_file() and dst.read_bytes() != src.read_bytes():
            bad.append(f"rule {rule}: {dst} differs from {src.relative_to(repo)}")
    for d in sorted(repo.glob("**/data/xdg")):
        for f in sorted(q for q in d.rglob("*") if q.is_file() and ".git" not in q.parts):
            for g, keys in ini(f).items():
                for k, v in keys.items():
                    rules["data/xdg keys"] = rules.get("data/xdg keys", 0) + 1
                    got = read(str(f.relative_to(d)), g, k)
                    if got != v:
                        bad.append(f"rule data/xdg: {f.relative_to(repo)} [{g}] {k}={v!r}, fresh user reads {got!r}")
    active = subprocess.run(["fc-conflist"], capture_output=True, text=True).stdout.splitlines() \
        if subprocess.run(["sh", "-c", "command -v fc-conflist"], capture_output=True).returncode == 0 else None
    for f in sorted((repo / "style/data/fontconfig").glob("*.conf")):
        dst = Path("/etc/fonts/conf.d") / f.name
        has("fontconfig", f, dst)
        if active is not None and not any(l.startswith("+") and f"{dst}:" in l for l in active):
            bad.append(f"rule fontconfig: {dst} not active in fc-conflist")
    for f in sorted((repo / "style/data").glob("*.colors")):
        has("colors", f, Path("/usr/share/color-schemes") / f.name)
    for f in sorted((repo / "style/data/konsole").glob("*")):
        if f.suffix in (".profile", ".colorscheme"):
            has("konsole", f, Path("/usr/share/konsole") / f.name)
    for kind in ("effects", "scripts"):
        for m in sorted((repo / "kwin" / kind).glob("*/metadata.json")):
            if (m.parent / "CMakeLists.txt").exists():  # C++ plugin (RVJ): built by image/components.txt, no Id in metadata
                so = f"kwin/{kind}/plugins/{m.parent.name}.so"
                if not any(Path(d, so).exists() for d in ("/usr/lib64/qt6/plugins", "/usr/lib/qt6/plugins")):
                    bad.append(f"kwin {kind}: C++ plugin {so} not installed")
                continue
            pid = json.loads(m.read_text())["KPlugin"]["Id"]
            has(f"kwin {kind}", m, Path(f"/usr/share/kwin/{kind}/{pid}/metadata.json"))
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
# KWin (RVI): each of our packages is switched on or off explicitly for a new user, the ones meant to run are on (Genie,
# zoom, the tiler so Meta+Shift+T works; tiling itself stays off per desktop), and no "on" key names a plugin that is
# not installed (RVI found /etc/xdg/kwinrc switching on the old lab ids while kwin/effects/skeuopear_* stayed off).
kw = {}
for kind in ("effects", "scripts"):
    for m in sorted(Path(f"/usr/share/kwin/{kind}").glob("skeuopear*/metadata.json")):
        pid = json.loads(m.read_text())["KPlugin"]["Id"]
        kw[pid] = read("kwinrc", "Plugins", f"{pid}Enabled")
for d in ("/usr/lib64/qt6/plugins", "/usr/lib/qt6/plugins"):  # C++ effects (R2Z skeuopear_maximise): Id = .so name
    for so in sorted(Path(d, "kwin/effects/plugins").glob("skeuopear*.so")):
        kw[so.stem] = read("kwinrc", "Plugins", f"{so.stem}Enabled")
session["kwin_plugins"] = kw
for pid in ("skeuopear_genie", "skeuopear_zoom", "skeuopear-tiler"):
    if kw.get(pid) != "true":
        bad.append(f"kwin: {pid} not installed + enabled for a new user (reads {kw.get(pid)!r})")
if unset := [p for p, v in kw.items() if v not in ("true", "false")]:
    bad.append(f"kwin: packages with no on/off default in /etc/xdg/kwinrc: {unset}")
xkw = configparser.ConfigParser(interpolation=None, strict=False); xkw.optionxform = str
xkw.read("/etc/xdg/kwinrc")
for k, v in (xkw["Plugins"].items() if xkw.has_section("Plugins") else []):
    pid = k.removesuffix("Enabled")
    if pid.startswith("skeuopear") and v == "true" and pid not in kw:
        bad.append(f"kwin: /etc/xdg/kwinrc switches on {pid}, which is not installed")
# Fedora Welcome Center (RVI, decided by R1C6: not part of the look): its kded module opens it at a login whose
# plasma-welcomerc [General] LastSeenVersion is empty, or after a significant (major/minor) upgrade since that version.
if Path("/usr/lib64/qt6/plugins/kf6/kded/kded_plasma_welcome.so").exists():
    lsv = read("plasma-welcomerc", "General", "LastSeenVersion")
    live = read("plasma-welcomerc", "General", "LiveEnvironment")
    ver = subprocess.run(["rpm", "-q", "--qf", "%{VERSION}", "plasma-workspace"], capture_output=True, text=True).stdout.split()[:1] or ["?"]
    vt = lambda s: tuple(int(x) for x in s.split(".")[:3] if x.isdigit())
    cur, prev = vt(ver[0]), vt(lsv)
    opens = live == "true" or not lsv or (cur > prev and cur[:2] != prev[:2])
    session["welcome_center"] = {"LastSeenVersion": lsv, "plasma": ver[0], "opens_at_first_login": opens}
    if opens:
        bad.append(f"Welcome Center would open at a new user's first login (LastSeenVersion {lsv!r}, Plasma {ver[0]})")
else:
    session["welcome_center"] = "plasma-welcome not installed"
# Tray (RVI): network/battery show the approved GREY placeholders (DECIDED, SC1), not Breeze's red states: the new
# user's icon theme has them (no colour class Plasma would recolour), and so does the Plasma style's icons/network.svg.
ith = read("kdeglobals", "Icons", "Theme")
grey = json.loads(Path("/repo/design/tokens.json").read_text())["color"]["text"]["dim"] if Path("/repo/design/tokens.json").exists() else None
tray = {"icon_theme": ith}
for n in ("network-wired-disconnected", "network-wireless-disconnected", "network-wireless-60", "battery-040", "battery-010"):
    f = Path(f"/usr/share/icons/{ith}/status/scalable/{n}.svg")
    t = f.read_text() if f.is_file() else ""
    tray[n] = bool(t) and "ColorScheme" not in t and (grey is None or grey in t)
pn = Path(f"/usr/share/plasma/desktoptheme/{ith}/icons/network.svg")
tray["plasma_style_network_elements"] = pn.read_text().count('<g id="network-') if pn.is_file() else 0
session["tray"] = tray
if not all(v for k, v in tray.items() if k != "icon_theme") or not ith:
    bad.append(f"tray: grey placeholders not what a new user gets: {tray}")
print(json.dumps({"session": session, "new_user_config_files": seeded, "keys_checked": n, "files_checked": len(man["files"]),
                  "repo_rules_checked": rules or "no /repo", "problems": bad}, indent=1))
sys.exit(1 if bad else 0)
