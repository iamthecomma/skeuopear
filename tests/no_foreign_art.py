#!/usr/bin/env python3
"""Art gate for the public repository: every picture, font or sound file must be listed (path + sha256) in
tests/art-allow.txt, so new art always enters on purpose and is reviewed; names that point at another vendor's
look are refused outright. The private skin's art never lives here (skins/ README).
    no_foreign_art.py REPO               check (exit 1 = unlisted/changed art or a refused name)
    no_foreign_art.py REPO --add FILE…   list FILE(s) after you have looked at them
"""
import hashlib, re, subprocess, sys
from pathlib import Path

ART = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".svgz", ".ico", ".icns", ".tif", ".tiff", ".bmp",
       ".ttf", ".otf", ".woff", ".woff2", ".wav", ".ogg", ".oga", ".aiff", ".aif", ".caf", ".mp3", ".car", ".tiff"}
REFUSED = re.compile(r"(apple|aqua|lucida|macos|mac_os|osx|cupertino|icns$)", re.I)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    repo = Path(sys.argv[1]).resolve(); allow_f = repo / "tests/art-allow.txt"
    allow = {}
    if allow_f.exists():
        for line in allow_f.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                h, rel = line.split(None, 1); allow[rel] = h
    if len(sys.argv) > 3 and sys.argv[2] == "--add":
        for f in sys.argv[3:]:
            p = Path(f).resolve(); allow[str(p.relative_to(repo))] = sha(p)
        allow_f.write_text("# sha256  path — art files that may live in this repository (tests/no_foreign_art.py)\n"
                           + "".join(f"{h}  {r}\n" for r, h in sorted(allow.items())))
        return 0
    files = subprocess.run(["git", "-C", str(repo), "ls-files", "-co", "--exclude-standard"], capture_output=True,
                           text=True, check=True).stdout.split("\n")
    bad, n = [], 0
    for rel in filter(None, files):
        p = repo / rel
        if not p.is_file():
            continue
        if REFUSED.search(Path(rel).name):
            bad.append(f"refused name: {rel}")
        if p.suffix.lower() in ART:
            n += 1
            if rel not in allow:
                bad.append(f"unlisted art: {rel}")
            elif allow[rel] != sha(p):
                bad.append(f"changed since listed: {rel}")
    print(f"art files: {n}, problems: {len(bad)}"); print("\n".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
