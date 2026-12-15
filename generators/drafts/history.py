"""Non-destructive drafts (round AC, 2026-11-25): before a part is redrawn, its current drawings are kept.

The user's rule: no redraw may lose a drawing. `snapshot()` copies every current file of a part
(a/b/c and any extra d…) to `drafts/<kind>/<part>/r<round>/` and appends an entry to the part's manifest
`history` list; the new round's files then take the usual paths, so Atelier keeps working unchanged.

    cd tools
    python3 -m drafts.history snapshot PART [PART ...] [--reason TEXT]   # by hand, e.g. before editing a module
    python3 -m drafts.history list [PART ...]                            # what each part has kept
    python3 -m drafts.history check                                      # every kept file still exists

`drafts.make objects …` and `drafts.make round2` call `snapshot()` themselves before writing, so a session cannot
forget it. A snapshot of drawings already kept (same round, same bytes) is not repeated.

Manifest entry, newest last:
    "history": [{"round": 3, "dir": "icons/calculator/r3", "files": {"a": "icons/calculator/r3/a.svg", …},
                 "titles": {"a": "Adding machine", …}, "note": "…", "review": {"pick": "a", "status": "approve",
                 "comment": "…", "updated": "…"}, "saved": ISO, "commit": "92ea9b4", "reason": "improve a"}]
Rounds drawn before this tool existed (2026-11-12/13 rounds 1–2 …) are only in git history: `git log -- drafts/icons/<part>`.
"""
from __future__ import annotations
import json, shutil, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DRAFTS = REPO / "drafts"
MANIFEST = DRAFTS / "manifest.json"
REVIEW = REPO / "selection" / "review.json"


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def _head() -> str:
    try:
        return subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _same(files: dict, kept: dict, root: Path) -> bool:
    """True when `kept` (an earlier history entry's files) holds exactly the bytes now in `files`."""
    if set(files) != set(kept):
        return False
    for v, rel in files.items():
        a, b = root / rel, root / kept[v]
        if not (a.is_file() and b.is_file()) or a.read_bytes() != b.read_bytes():
            return False
    return True


def snapshot(part: dict, review_item: dict | None = None, reason: str = "", root: Path = DRAFTS) -> dict | None:
    """Keep the current files of one manifest part (mutates `part["history"]`; the caller saves the manifest).
    Returns the history entry (new, or the existing one when these exact drawings were already kept), or None when
    the part has no files yet (a KDE part never drawn)."""
    files = {v: rel for v, rel in (part.get("files") or {}).items() if (root / rel).is_file()}
    if not files:
        return None
    hist = part.setdefault("history", [])
    for h in hist:
        if _same(files, h.get("files", {}), root):
            return h
    rnd = int(part.get("round") or 1)
    base = root / part["kind"] / part["part"]
    d, n = base / f"r{rnd}", 2
    while d.exists():                       # same round kept before with other bytes (redrawn without a new round)
        d, n = base / f"r{rnd}-{n}", n + 1
    d.mkdir(parents=True)
    kept = {}
    for v, rel in sorted(files.items()):
        src = root / rel
        dst = d / src.name
        shutil.copy2(src, dst)
        if dst.read_bytes() != src.read_bytes():
            raise SystemExit(f"history: copy of {src} is not identical, stopping before anything is redrawn")
        kept[v] = dst.relative_to(root).as_posix()
    it = review_item or {}
    entry = {"round": rnd, "dir": d.relative_to(root).as_posix(), "files": kept,
             "titles": dict(part.get("titles") or {}), "note": part.get("note", ""),
             "review": {k: it.get(k, "") for k in ("pick", "status", "comment", "updated")},
             "saved": _now(), "commit": _head(), "reason": reason}
    hist.append(entry)
    return entry


def _load():
    man = json.loads(MANIFEST.read_text())
    rev = json.loads(REVIEW.read_text()) if REVIEW.exists() else {"items": {}}
    return man, rev


def _save(man):
    MANIFEST.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")


def _find(man, name):
    for p in man["parts"]:
        if p["part"] == name or p["key"] == name:
            return p
    raise SystemExit(f"history: no part {name!r} in {MANIFEST}")


def main(argv):
    if not argv or argv[0] not in ("snapshot", "list", "check"):
        print(__doc__)
        return 2
    man, rev = _load()
    if argv[0] == "snapshot":
        reason, names, it = "", [], iter(argv[1:])
        for a in it:
            if a == "--reason":
                reason = next(it, "")
            else:
                names.append(a)
        for name in names:
            p = _find(man, name)
            n0 = len(p.get("history", []))
            e = snapshot(p, rev.get("items", {}).get(p["key"]), reason or "kept by hand")
            print(f"{p['part']}: " + ("nothing drawn yet" if e is None else
                                      (f"kept in {e['dir']}" if len(p['history']) > n0 else f"already kept in {e['dir']}")))
        _save(man)
        return 0
    if argv[0] == "list":
        want = set(argv[1:])
        for p in man["parts"]:
            if (want and p["part"] not in want) or (not want and not p.get("history")):
                continue
            print(f"{p['key']} (now round {p.get('round', '?')}):")
            for h in p.get("history", []):
                t = ", ".join(f"{v} = {h['titles'].get(v, '?')}" for v in h["files"])
                r = h.get("review", {})
                print(f"   {h['dir']:<34} {t}   [{r.get('status') or 'no verdict'}{' pick ' + r['pick'] if r.get('pick') else ''}]"
                      f"  {h.get('reason', '')}")
        return 0
    bad = [(p["part"], rel) for p in man["parts"] for h in p.get("history", []) for rel in h["files"].values()
           if not (DRAFTS / rel).is_file()]
    for part, rel in bad:
        print(f"MISSING {part}: {rel}")
    print(f"history check: {sum(len(p.get('history', [])) for p in man['parts'])} entries, {len(bad)} missing files")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
