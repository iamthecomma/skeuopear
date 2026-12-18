#!/usr/bin/env python3
"""Login screen = lock screen look (GREET1), read-only: no service is touched, nothing is written.
Purpose: the plasmalogin greeter (Plasma Login Manager 6.8) has its QML compiled in; its look comes from plasmalogin's
  config ([Greeter] WallpaperPluginId, ShowClock, [Greeter][Wallpaper][<plugin>][General] Image) and from the greeter
  account's kdeglobals (/etc/xdg). This reads the config the way plasma-login-greeter layers it and compares it with
  the lock screen a new account gets (/etc/xdg/kscreenlockerrc) and with the image's drop-in.
Layering (plasma-login-manager src/frontend/settings/plasmaloginsettings.cpp, KConfig::addConfigSources: a later source
  overrides an earlier one, the main file overrides all): /etc/plasmalogin.conf.d/* < /usr/lib/plasmalogin/defaults.conf
  < /usr/lib/plasmalogin/plasmalogin.conf.d/* < /etc/plasmalogin.conf. Measured 2026-12-18 in a nested KWin: with only
  Fedora's defaults.conf the wallpaper process draws Fedora's picture; with our conf.d file it draws ours.
Checks (JSON with --json, else one line each; exit 1 if any fails):
  login_screen_dropin   /usr/lib/plasmalogin/plasmalogin.conf.d/50-skeuopear.conf exists
  login_screen_theme    effective greeter wallpaper plugin + image = the lock screen's; clock shown; the greeter's
                        default global theme (kdeglobals [KDE] LookAndFeelPackage in /etc/xdg) is Skeuopear
  python3 -I login_screen_check.py [--json] [--root /]
"""
import argparse, configparser, json, sys
from pathlib import Path


def ini(paths):
    cp = configparser.ConfigParser(interpolation=None, strict=False, comment_prefixes=("#", ";"))
    cp.optionxform = str
    for p in paths:
        try:
            cp.read_string("[__top__]\n" + Path(p).read_text(errors="replace"), source=str(p))
        except (OSError, configparser.Error):
            continue
    return cp


def get(cp, group, key):
    return cp.get(group, key, fallback=None) if cp.has_section(group) else None


def run(root: Path) -> dict:
    r = lambda p: root / p.lstrip("/")
    srcs = sorted(r("/etc/plasmalogin.conf.d").glob("*")) + [r("/usr/lib/plasmalogin/defaults.conf")] \
        + sorted(r("/usr/lib/plasmalogin/plasmalogin.conf.d").glob("*")) + [r("/etc/plasmalogin.conf")]
    login = ini([p for p in srcs if p.is_file()])
    lock = ini([r("/etc/xdg/kscreenlockerrc")])
    glob_ = ini([r("/etc/xdg/kdeglobals")])
    out = {}
    drop = r("/usr/lib/plasmalogin/plasmalogin.conf.d/50-skeuopear.conf")
    out["login_screen_dropin"] = {"ok": drop.is_file(), "detail": str(drop)}
    lplug = get(lock, "Greeter", "WallpaperPlugin") or "org.kde.image"
    limg = get(lock, f"Greeter][Wallpaper][{lplug}][General", "Image")
    gplug = get(login, "Greeter", "WallpaperPluginId") or "org.kde.image"
    gimg = get(login, f"Greeter][Wallpaper][{gplug}][General", "Image")
    clock = (get(login, "Greeter", "ShowClock") or "true").lower() == "true"
    lnf = get(glob_, "KDE", "LookAndFeelPackage")
    bad = []
    if not limg:
        bad.append("lock screen has no image in /etc/xdg/kscreenlockerrc")
    if (gplug, gimg) != (lplug, limg):
        bad.append(f"login wallpaper {gplug} {gimg!r} != lock {lplug} {limg!r}")
    if not clock:
        bad.append("login clock hidden")
    if lnf != "Skeuopear":
        bad.append(f"greeter global theme (/etc/xdg/kdeglobals LookAndFeelPackage) = {lnf!r}")
    out["login_screen_theme"] = {"ok": not bad, "detail": "; ".join(bad) or
                                 f"wallpaper {gplug} {gimg}, clock on, global theme {lnf}"}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--root", type=Path, default=Path("/"))
    a = ap.parse_args()
    res = run(a.root)
    if a.json:
        print(json.dumps(res, indent=1))
    else:
        for k, v in res.items():
            print(f"{'OK  ' if v['ok'] else 'FAIL'} {k}: {v['detail']}")
    sys.exit(0 if all(v["ok"] for v in res.values()) else 1)
