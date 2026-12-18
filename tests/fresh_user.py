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
  Icons (R2N): theme Skeuopear (inherits breeze-dark), every name of every approved icon (vendored picks, /repo) is in
  it, scalable drawings also as PNG at 16-256 px + @2x of the right pixel size, symbolic ones SVG only, our own top-bar
  glyph at 16/22/24; KIconLoader as the new user (kiconfinder6) finds approved names in Skeuopear and a name we do not
  draw in breeze-dark (the only fallback).
  Top-bar battery: battery B (R3G) reverted (user 2026-12-18): no org.skeuopear.battery, the stock battery always shown
  in the tray, the existing-account update script installed; battery-* icons are Skeuopear's (battery-010 critical red).
  Sidebar places + wallet (R3F): a new account's first user-places.xbel gets the symbolic places (skel marker, user
  units, hook; an account without the marker is not touched); the login manager's PAM opens (creates) the wallet.
  Login screen (GREET1): tests/deploy/login_screen_check.py (greeter wallpaper + clock = the lock screen's).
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
        if f.suffix == ".profile":  # R3K: every shipped profile (graphite default, optional Musgo) finds its scheme
            p = ini(f)
            cs = p.get("Appearance", {}).get("ColorScheme", "")
            if not (Path("/usr/share/konsole") / f"{cs}.colorscheme").exists():
                bad.append(f"konsole: {f.name} ColorScheme={cs!r} has no /usr/share/konsole/{cs}.colorscheme")
            if p.get("General", {}).get("Name") != f.stem:  # Konsole saves edits under Name: keep it = file name
                bad.append(f"konsole: {f.name} Name={p.get('General', {}).get('Name')!r} differs from the file name")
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
    # top-bar battery: battery B (R3G) REVERTED (user 2026-12-18): no plasmoid, the stock battery "Always shown" in the
    # tray with the Skeuopear battery-* icons; existing accounts get the same from pre-shell-layout, run before plasmashell
    # starts (BOOT1 2026-12-18: NOT a Plasma update script, which hung the panel at login)
    upd = Path("/usr/libexec/skeuopear/pre-shell-layout")
    session["battery_bar"] = {
        "no_widget": "org.skeuopear.battery" not in widgets,
        "not_installed": not Path("/usr/share/plasma/plasmoids/org.skeuopear.battery").exists(),
        "stock_shown_in_tray": 'writeConfig("shownItems", ["org.kde.plasma.battery"])' in t and "hiddenItems" not in t,
        "pre_shell_tool": upd.is_file() and "org.skeuopear.battery" in upd.read_text(),
        "no_plasma_update_scripts": not __import__("glob").glob(
            "/usr/share/plasma/shells/*/contents/updates/skeuopear-*.js")}
    if not all(session["battery_bar"].values()):
        bad.append(f"layout: battery B not reverted: {session['battery_bar']}")
    # ART2: Kickoff's bar icon is an icon NAME (the square bar pear, bar colour), and the image's theme ships it
    pear_icon = Path("/usr/share/icons/Skeuopear/status/scalable/skeuopear-pear-symbolic.svg")
    session["bar_pear"] = {"layout_uses_name": 'writeConfig("icon", "skeuopear-pear-symbolic")' in t,
                           "theme_ships_it": pear_icon.is_file(),
                           "migration_step": upd.is_file() and "kickoff-pear" in upd.read_text()}
    if not all(session["bar_pear"].values()):
        bad.append(f"layout: bar pear icon not wired: {session['bar_pear']}")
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
# Login screen (GREET1): the plasmalogin greeter shows the lock screen's wallpaper and clock for every account (image
# drop-in /usr/lib/plasmalogin/plasmalogin.conf.d/50-skeuopear.conf over Fedora's defaults.conf; read-only check)
lsc = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve().parent / "deploy/login_screen_check.py"), "--json"],
                     capture_output=True, text=True)
try:
    session["login_screen"] = json.loads(lsc.stdout)
except ValueError:
    session["login_screen"] = {"login_screen_theme": {"ok": False, "detail": f"no result (rc {lsc.returncode}) {lsc.stderr[-300:]}"}}
bad += [f"{k}: {v['detail']}" for k, v in session["login_screen"].items() if not v["ok"]]
for pid in ("skeuopear_genie", "skeuopear_zoom", "skeuopear-tiler", "skeuopear-overview-gesture", "skeuopear_missioncontrol"):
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
# Reduce Motion (MOTION1): the switch defaults off; motion-sync turns it on (our effects + scale fade + fadedesktop) and
# off again leaving kwinrc as it was (no [$d] marker hiding /etc/xdg); the units that make it live are installed + enabled
motion = {"default": read("skeuopearrc", "Motion", "ReduceMotion")}
SYNC, UW2 = Path("/usr/libexec/skeuopear/motion-sync"), Path("/usr/lib/systemd/user")
motion["units"] = all((UW2 / u).is_file() for u in ("skeuopear-motion.path", "skeuopear-motion.service")) and \
    (UW2 / "default.target.wants/skeuopear-motion.path").resolve() == (UW2 / "skeuopear-motion.path").resolve() and \
    (UW2 / "plasma-workspace.target.wants/skeuopear-motion.service").resolve() == (UW2 / "skeuopear-motion.service").resolve()
if SYNC.is_file():
    msaved = {n: (cfg / n).read_bytes() if (cfg / n).exists() else None for n in ("kwinrc", "skeuopearrc")}
    as_user("kwriteconfig6", "--file", "skeuopearrc", "--group", "Motion", "--key", "ReduceMotion", "true")
    motion["sync_on_rc"] = as_user("env", "MOTION_SYNC_NO_DBUS=1", str(SYNC)).returncode
    motion["on"] = {k: read("kwinrc", g, k) for g, k in (("Effect-skeuopear_genie", "ReduceMotion"), ("Effect-scale", "InScale"),
                                                          ("Effect-scale", "Duration"), ("Plugins", "slideEnabled"))}
    as_user("kwriteconfig6", "--file", "skeuopearrc", "--group", "Motion", "--key", "ReduceMotion", "false")
    motion["sync_off_rc"] = as_user("env", "MOTION_SYNC_NO_DBUS=1", str(SYNC)).returncode
    after = (cfg / "kwinrc").read_bytes() if (cfg / "kwinrc").exists() else None
    motion["off_restores_kwinrc"] = after == msaved["kwinrc"] or (msaved["kwinrc"] is None and after is not None and not after.strip())
    motion["off_scale"] = read("kwinrc", "Effect-scale", "InScale")
    for n, b in msaved.items():
        (cfg / n).unlink(missing_ok=True) if b is None else (cfg / n).write_bytes(b)
session["reduce_motion"] = motion
if motion["default"] != "false" or not motion["units"] or not SYNC.is_file() or motion.get("sync_on_rc") or motion.get("sync_off_rc") \
        or motion.get("on") != {"ReduceMotion": "true", "InScale": "1.0", "Duration": "150", "slideEnabled": "false"} \
        or not motion.get("off_restores_kwinrc") or motion.get("off_scale") != "0.9":
    bad.append(f"reduce motion: {motion}")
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
tok = json.loads(Path("/repo/design/tokens.json").read_text())["color"] if Path("/repo/design/tokens.json").exists() else None
grey = tok["text"]["label"] if tok else None   # ART2: every bar glyph in the menu-text colour (was text.dim)
red = tok["battery"]["critical"] if tok else None     # R3G: battery-010 is the battery B's critical red, not grey
tray = {"icon_theme": ith}
for n, want in (("network-wired-disconnected", grey), ("network-wireless-disconnected", grey), ("network-wireless-60", grey),
                ("battery-040", grey), ("battery-010", red)):
    f = Path(f"/usr/share/icons/{ith}/status/scalable/{n}.svg")
    t = f.read_text() if f.is_file() else ""
    tray[n] = bool(t) and "ColorScheme" not in t and (want is None or want in t)
pn = Path(f"/usr/share/plasma/desktoptheme/{ith}/icons/network.svg")
tray["plasma_style_network_elements"] = pn.read_text().count('<g id="network-') if pn.is_file() else 0
session["tray"] = tray
if not all(v for k, v in tray.items() if k != "icon_theme") or not ith:
    bad.append(f"tray: grey placeholders not what a new user gets: {tray}")
ICONS = Path("/usr/share/icons/Skeuopear")
icons = {}


def png_px(f: Path) -> tuple[int, int]:
    if not f.is_file():
        return (0, 0)
    b = f.read_bytes()[:24]
    return (int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")) if b[:8] == b"\x89PNG\r\n\x1a\n" else (0, 0)


idx = ICONS / "index.theme"
if not idx.is_file():
    bad.append(f"{idx} missing")
else:
    import configparser, re as _re
    cp = configparser.ConfigParser(interpolation=None, strict=False); cp.optionxform = str
    cp.read_string(idx.read_text())
    head = cp["Icon Theme"]
    dirs = [d for d in head.get("Directories", "").split(",") if d]
    if not head.get("Inherits", "").startswith("breeze-dark"):
        bad.append(f"icons: Inherits={head.get('Inherits')!r}, want breeze-dark first (the only fallback)")
    if not Path("/usr/share/icons/breeze-dark/index.theme").is_file():
        bad.append("icons: breeze-dark (the fallback) is not in the image")
    nodir = [d for d in dirs if not (ICONS / d).is_dir() or d not in cp]
    if nodir:
        bad.append(f"icons: Directories without a folder or section: {nodir[:5]}")
    have = {}
    for f in ICONS.glob("*/*/*"):
        if f.suffix in (".png", ".svg"):
            have.setdefault(f.stem, set()).add(f.parent.relative_to(ICONS).as_posix())
    man_d = json.loads(Path("/repo/generators/vendor/picks/drafts/manifest.json").read_text())
    rev = json.loads(Path("/repo/generators/vendor/picks/selection/review.json").read_text())["items"]
    approved = [q for q in man_d["parts"] if q["kind"] == "icons" and rev.get(q["key"], {}).get("status") == "approve"]
    names = sorted({n for q in approved for n in q["names"]})
    absent = [n for n in names if n not in have]
    if absent:
        bad.append(f"icons: {len(absent)} approved names not in the theme: {absent[:8]}")
    sizes = {**{f"{n}": n for n in (16, 22, 24, 32, 48, 64, 128, 256)}, **{f"{n}@2x": 2 * n for n in (16, 22, 24, 32, 48, 64, 128)}}
    wrong, scal = [], 0
    for svg in sorted(ICONS.glob("*/scalable/*.svg")):
        if svg.stem.endswith("-symbolic"):     # symbolic names stay SVG (the tray placeholders keep theirs in status/scalable)
            continue
        scal += 1
        c = svg.parent.parent.name
        for sub, px in sizes.items():
            got = ICONS / c / sub / f"{svg.stem}.png"
            if (ICONS / c / sub / f"{svg.stem}.svg").exists():
                continue                      # a fixed-size drawing (own glyph) wins over the render
            if png_px(got) != (px, px):
                wrong.append(f"{c}/{sub}/{svg.stem}.png {png_px(got) if got.exists() else 'missing'}")
    if wrong:
        bad.append(f"icons: {len(wrong)} PNG renders missing or wrong size: {wrong[:5]}")
    sym_png = [str(f.relative_to(ICONS)) for f in ICONS.glob("*/*/*-symbolic.png")]
    if sym_png:
        bad.append(f"icons: symbolic icons rendered to PNG (must stay SVG, recoloured): {sym_png[:3]}")
    glyph = [f"apps/{s}/system-search.svg" for s in ("16", "22", "24", "16@2x", "22@2x", "24@2x", "glyphs")]
    if not all((ICONS / g).is_file() for g in glyph):
        bad.append("icons: our own top-bar glyph system-search is not at 16/22/24 (+@2x, glyphs)")
    found = {}
    for n in ("folder", "user-trash", "system-file-manager", "system-search", "utilities-terminal", "preferences-system"):
        found[n] = as_user("env", "QT_QPA_PLATFORM=offscreen", "kiconfinder6", n).stdout.strip()
    ours = [n for n, f in found.items() if n in have and not f.startswith(str(ICONS) + "/")]
    if ours:
        bad.append(f"icons: KIconLoader (new user) does not take these from Skeuopear: { {n: found[n] for n in ours} }")
    # Dolphin's Trash row (BUGS P3-4, R4Tc): DolphinPlacesModel asks QIcon::fromTheme("user-trash"[-full]) at sidebar
    # size; KIconLoader tries .png in every size folder before any .svg, so the small symbolic bins ship as PNG. Ask
    # the real loader (KDE platform theme, as the new user) and count coloured pixels: the line bin is grey.
    probe = ("import sys\nfrom PySide6.QtWidgets import QApplication\nfrom PySide6.QtGui import QIcon\n"
             "a = QApplication(sys.argv)\nfor n in ('user-trash', 'user-trash-full'):\n"
             " for s in (16, 22, 24):\n  im = QIcon.fromTheme(n).pixmap(s, s).toImage()\n"
             "  px = [im.pixelColor(x, y) for x in range(im.width()) for y in range(im.height())]\n"
             "  ink = [c for c in px if c.alpha() > 128]\n"
             "  sat = [c for c in ink if max(c.red(), c.green(), c.blue()) - min(c.red(), c.green(), c.blue()) > 40]\n"
             "  print(n, s, len(ink), len(sat))\n")
    r = as_user("env", "QT_QPA_PLATFORM=offscreen", "QT_QPA_PLATFORMTHEME=kde", "python3", "-c", probe)
    trash_small = {}
    for ln in r.stdout.split("\n"):
        f = ln.split()
        if len(f) == 4:
            trash_small[f"{f[0]}@{f[1]}"] = {"ink": int(f[2]), "coloured": int(f[3])}
    if len(trash_small) != 6:
        bad.append(f"icons: user-trash probe gave no answer (rc {r.returncode}): {r.stderr.strip()[-300:]}")
    elif any(v["ink"] == 0 or v["coloured"] > 0 for v in trash_small.values()):
        bad.append(f"icons: Dolphin's Trash row at 16-24 px is not the grey line bin (colour basket?): {trash_small}")
    found["trash_small_qicon"] = trash_small
    breeze = sorted(f.stem for f in Path("/usr/share/icons/breeze-dark/actions/22").glob("*.svg"))
    other = next((n for n in breeze if n not in have and not n.endswith("-symbolic")), None)
    if other:
        found[other] = as_user("env", "QT_QPA_PLATFORM=offscreen", "kiconfinder6", other).stdout.strip()
        if "/breeze-dark/" not in found[other] and "/breeze/" not in found[other]:
            bad.append(f"icons: {other} (not drawn by us) should fall back to Breeze, KIconLoader gave {found[other]!r}")
    icons = {"directories": len(dirs), "approved_parts": len(approved), "approved_names": len(names), "absent": len(absent),
             "scalable_svgs": scal, "pngs": sum(1 for _ in ICONS.rglob("*.png")), "wrong_png": len(wrong),
             "kiconfinder": found}
# Sidebar places (R3F): a NEW account's first user-places.xbel (KIO writes it when a places list first opens) gets the
# symbolic places; the account carries /etc/skel's marker, the user units run the hook. Here the hook runs on a file with
# KIO's default icon names (no systemd user manager in a container; tests/nested_shell.sh does it on Dolphin's real
# file), then once more on the same file with no marker (an existing account): it must not change. The account is put
# back as useradd left it (marker, no xbel), so the later checks in this container start fresh.
places = {}
SKMARK = Path("/etc/skel/.local/state/skeuopear/new-user-places")
mark = home / ".local/state/skeuopear/new-user-places"
xbel = home / ".local/share/user-places.xbel"
hook = Path("/usr/libexec/skeuopear/new-user-places")
UW = Path("/usr/lib/systemd/user")
places["skel_marker"] = SKMARK.is_file()
places["account_has_marker"] = mark.is_file()
places["units_enabled"] = all((UW / u).is_file() and (UW / "default.target.wants" / u).resolve() == (UW / u).resolve()
                              for u in ("skeuopear-new-user-places.path", "skeuopear-new-user-places.service"))
tbl = Path("/usr/share/skeuopear/sidebar-places.json")
if not (places["skel_marker"] and places["account_has_marker"] and places["units_enabled"] and hook.is_file() and tbl.is_file()):
    bad.append(f"sidebar places: marker/units/hook/table missing for a new user: {places}")
else:
    table = json.loads(tbl.read_text())["mapping"]
    bm = "".join(f'<bookmark href="file:///p{i}"><title>p{i}</title><info><metadata owner="http://freedesktop.org">'
                 f'<bookmark:icon name="{k}"/></metadata></info></bookmark>\n' for i, k in enumerate(sorted(table)))
    bm += ('<bookmark href="file:///mine"><title>mine</title><info><metadata owner="http://freedesktop.org">'
           '<bookmark:icon name="folder-green"/></metadata></info></bookmark>\n')   # not in the table: stays
    kio = ('<?xml version="1.0" encoding="UTF-8"?>\n<xbel xmlns:bookmark="http://www.freedesktop.org/standards/'
           'desktop-bookmarks">\n' + bm + "</xbel>\n")
    tmp = Path("/tmp/r3f-user-places.xbel"); tmp.write_text(kio); tmp.chmod(0o644)
    as_user("mkdir", "-p", str(xbel.parent)); as_user("cp", str(tmp), str(xbel))
    places["hook_rc"] = as_user(str(hook)).returncode
    got = xbel.read_text()
    left = sorted(k for k in table if f'name="{k}"' in got)
    places["places_changed"] = len(table) - len(left)
    places["marker_gone"] = not mark.exists()
    if places["hook_rc"] or left or not places["marker_gone"] or 'name="folder-green"' not in got:
        bad.append(f"sidebar places: new account not switched to symbolic (still {left[:5]}): {places}")
    as_user("cp", str(tmp), str(xbel)); as_user(str(hook))   # existing account: no marker
    places["no_marker_untouched"] = xbel.read_text() == kio
    if not places["no_marker_untouched"]:
        bad.append("sidebar places: the hook changed an account WITHOUT the marker (existing users must keep their file)")
    for f in xbel.parent.glob("user-places.xbel*"):
        f.unlink()
    as_user("cp", str(SKMARK), str(mark)); tmp.unlink()
    places["restored"] = mark.is_file() and not xbel.exists()
# KDE Wallet (R3F): a new user must never get the "create a new wallet" wizard. kded6's accounts module starts signond,
# which opens the wallet; kwalletd asks to create one only when none exists. At a real login pam_kwallet (Kinoite base)
# hands kwalletd the password hash and kwalletd CREATES the wallet then (pamOpen), so nothing asks. Needs: the module, the
# login manager's PAM stack with auth + session auto_start lines, and the wallet not switched off for new users.
wallet = {"pam_module": next((str(m) for d in ("/usr/lib64/security", "/usr/lib/security")
                              for m in Path(d).glob("pam_kwallet*.so")), None)}
for name in ("plasmalogin", "sddm"):
    pf = next((Path(d) / name for d in ("/etc/pam.d", "/usr/lib/pam.d") if (Path(d) / name).is_file()), None)
    if pf:
        lines = [l.split() for l in pf.read_text().splitlines() if "pam_kwallet" in l and not l.lstrip().startswith("#")]
        wallet[name] = {"file": str(pf), "auth": any(l[0].lstrip("-") == "auth" for l in lines),
                        "session_auto_start": any(l[0].lstrip("-") == "session" and "auto_start" in l for l in lines)}
wallet["enabled_for_new_user"] = read("kwalletrc", "Wallet", "Enabled") or "(default true)"
session["wallet"] = wallet
pams = [v for k, v in wallet.items() if isinstance(v, dict)]
if not wallet["pam_module"] or not pams or not all(v["auth"] and v["session_auto_start"] for v in pams) \
        or wallet["enabled_for_new_user"] == "false":
    bad.append(f"kwallet: a new user's wallet is not opened by PAM at login (the wizard could show): {wallet}")
# R3W: the wheel changes a control only after a click. Qt Quick parts in place: our style's Slider/SpinBox/ComboBox
# (listed in its qmldir), the Plasma components overlays (marked lines) and that module's qmldir without "prefer"
# (with it QML would load the copies compiled into libplasma and ignore ours). Behaviour: tests/wheel_focus.py.
qml = Path("/usr/lib64/qt6/qml/org/kde")
wheel = {"style": {}, "plasma": {}}
sty = (qml / "skeuopear/qmldir").read_text() if (qml / "skeuopear/qmldir").exists() else ""
for c in ("Slider", "SpinBox", "ComboBox"):
    f = qml / "skeuopear" / f"{c}.qml"
    wheel["style"][c] = f.exists() and "WheelPolicy.needsFocus" in f.read_text() and f"{c} 1.0 {c}.qml" in sty
    f = qml / "plasma/components" / f"{c}.qml"
    wheel["plasma"][c] = f.exists() and "Skeuopear R3W" in f.read_text()
pq = qml / "plasma/components/qmldir"
wheel["plasma_qmldir_prefer"] = [l for l in pq.read_text().splitlines() if l.startswith("prefer ")] if pq.exists() else "missing"
dtrc = Path("/etc/skel/.var/app/org.darktable.Darktable/config/darktable/darktablerc")   # darktable's own key (bauhaus
wheel["darktable_skel"] = dtrc.exists() and "darkroom/ui/sidebar_scroll_default=TRUE" in dtrc.read_text()  # sliders)
wheel["gtk3_module"] = Path("/usr/lib64/gtk-3.0/modules/libskeuopear-wheel-focus.so").exists()
envd = Path("/usr/lib/environment.d/60-skeuopear.conf")
wheel["gtk3_env"] = envd.exists() and "skeuopear-wheel-focus" in envd.read_text()
if not all(wheel["style"].values()) or not all(wheel["plasma"].values()) or wheel["plasma_qmldir_prefer"] \
        or not wheel["gtk3_module"] or not wheel["gtk3_env"] or not wheel["darktable_skel"]:
    bad.append(f"wheel-needs-focus QML overlays not in place: {wheel}")
session["wheel_focus_overlays"] = wheel
print(json.dumps({"session": session, "icons": icons, "places": places, "new_user_config_files": seeded, "keys_checked": n, "files_checked": len(man["files"]),
                  "repo_rules_checked": rules or "no /repo", "problems": bad}, indent=1))
sys.exit(1 if bad else 0)
