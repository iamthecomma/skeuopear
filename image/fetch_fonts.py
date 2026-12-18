#!/usr/bin/env python3
"""Fetch the fonts the image ships (style/data/fonts/fonts.lock) into <root>/usr/share/fonts/skeuopear/.
Purpose: Ubuntu, Ubuntu Mono (D2 UI + terminal fonts), CMU Serif and Andada Pro (big titles only) have no Fedora package;
  /etc/xdg/kdeglobals names Ubuntu, so without them every bar and window drew Noto Sans (ART1, STYLE1 2026-12-18).
Invariants: every file's sha256 must match the lock (a changed upstream file stops the build); a cache dir
  ($SKEUOPEAR_FONT_CACHE) is used when it holds the right bytes, so local runs need no network.
    python3 image/fetch_fonts.py --out <root dir>
"""
import argparse, hashlib, os, pathlib, sys, time, urllib.request

LOCK = pathlib.Path(__file__).resolve().parent.parent / "style/data/fonts/fonts.lock"


def entries():
    for line in LOCK.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            sha, rel, url = line.split(None, 2)
            yield sha, rel, url.strip()


def fetch(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception as e:  # network blip: retry, then fail the build
            if attempt == 3:
                raise SystemExit(f"fetch_fonts: {url}: {e}")
            time.sleep(5 * (attempt + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dest = pathlib.Path(a.out) / "usr/share/fonts/skeuopear"
    cache = os.environ.get("SKEUOPEAR_FONT_CACHE")
    n = 0
    for sha, rel, url in entries():
        data = None
        if cache:
            p = pathlib.Path(cache) / pathlib.Path(rel).name
            if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == sha:
                data = p.read_bytes()
        if data is None:
            data = fetch(url)
        got = hashlib.sha256(data).hexdigest()
        if got != sha:
            raise SystemExit(f"fetch_fonts: {rel}: sha256 {got} != pinned {sha} ({url})")
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        out.chmod(0o644)
        n += 1
    print(f"fetch_fonts: {n} files -> {dest}")


if __name__ == "__main__":
    main()
