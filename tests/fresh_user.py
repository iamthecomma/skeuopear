#!/usr/bin/env python3
"""Fresh-user check: a brand-new account (empty ~/.config) reads every default the image declares.
Purpose: proves the look ships as system defaults (/etc/xdg) and not as files copied into homes.
  Run as root inside the image: creates user 'skeutest', reads each key of /usr/share/skeuopear/defaults.json with
  kreadconfig6 as that user. Also fails when /etc/skel carries KDE config (it would shadow /etc/xdg).
  With the repository mounted at /repo (tests/run.sh), the install RULES of generators/image_build.py are also checked
  from the repo side, so a rule that silently stops picking files up fails here instead of shrinking defaults.json:
  every */data/xdg INI key, style/data/fontconfig/*.conf (same bytes in /etc/fonts/conf.d and active for fontconfig),
  style/data/*.colors, style/data/konsole profiles/schemes, kwin/{effects,scripts} packages, motion-lab r1g_* effects.
"""
import ast, configparser, json, subprocess, sys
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
    # every skeuopear effect the shipped kwinrc switches on must exist under that Id (RVJ: "skeuopear-zoom" matched nothing)
    kw = Path("/etc/xdg/kwinrc")
    for l in (kw.read_text().splitlines() if kw.exists() else []):
        k, _, v = l.partition("=")
        if k.startswith("skeuopear") and k.endswith("Enabled") and v.strip() == "true":
            pid = k.removesuffix("Enabled")
            if not (Path(f"/usr/share/kwin/effects/{pid}").is_dir() or Path(f"/usr/share/kwin/scripts/{pid}").is_dir()
                    or any(Path(d, f"kwin/effects/plugins/{pid}.so").exists() for d in ("/usr/lib64/qt6/plugins", "/usr/lib/qt6/plugins"))):
                bad.append(f"/etc/xdg/kwinrc enables {pid}, but no effect/script has that Id")
    src = (repo / "generators/image_build.py").read_text()
    dropped = ast.literal_eval(next(l.split("=", 1)[1] for l in src.splitlines() if l.startswith("LAB_DROPPED")))
    for m in sorted((repo / "kwin/motion-lab/effects").glob("r1g_*/metadata.json")):
        if m.parent.name not in dropped:   # metadata.json is rewritten (Id); the code must be the repo's
            pid = "skeuopear-" + m.parent.name.removeprefix("r1g_")
            for f in sorted(q for q in m.parent.rglob("*") if q.is_file() and q.name != "metadata.json"):
                has("motion-lab", f, Path(f"/usr/share/kwin/effects/{pid}") / f.relative_to(m.parent))
            has("motion-lab", m, Path(f"/usr/share/kwin/effects/{pid}/metadata.json"), same=False)
for rel in man["files"]:
    if not (Path("/usr/share") / rel).exists():
        bad.append(f"/usr/share/{rel} missing")
print(json.dumps({"new_user_config_files": seeded, "keys_checked": n, "files_checked": len(man["files"]),
                  "repo_rules_checked": rules or "no /repo", "problems": bad}, indent=1))
sys.exit(1 if bad else 0)
