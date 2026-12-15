#!/usr/bin/env python3
"""Fresh-user check: a brand-new account (empty ~/.config) reads every default the image declares.
Purpose: proves the look ships as system defaults (/etc/xdg) and not as files copied into homes.
  Run as root inside the image: creates user 'skeutest', reads each key of /usr/share/skeuopear/defaults.json with
  kreadconfig6 as that user. Also fails when /etc/skel carries KDE config (it would shadow /etc/xdg).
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
print(json.dumps({"new_user_config_files": seeded, "keys_checked": n, "files_checked": len(man["files"]), "problems": bad}, indent=1))
sys.exit(1 if bad else 0)
