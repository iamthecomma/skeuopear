"""The style library (round AC, 2026-11-25): drawings kept for reuse although no theme uses them, grouped by style.

The user's rule (memory atelier-non-destructive-style-library): archived icons, ideas and assets go to a style library,
grouped with the other drawings of the same style, each with a findable name (what it depicts + its style), never
"part-x design b". Atelier shows it in Browse › Icons › Style library (read-only there).

    library/index.json                      {"format": 1, "styles": {slug: {title, description}}, "assets": [...]}
    library/<style>/<asset-slug>.svg        a COPY of the drawing (the source is never moved or changed)

    cd tools
    python3 library.py add --part P --design b --style S --title "Oxblood expanding file — Skeuopear object"
                           [--depicts "…"] [--tags a,b] [--note "…"] [--round 3]   # --round: take it from drafts history
    python3 library.py add-file FILE --style S --title "…" [--depicts …] [--tags …] [--note …]   # a drawing not in the drafts
    python3 library.py styles | list [--style S] | search WORDS | check
    python3 library.py add-style SLUG --title "…" --description "…"

Asset: {id, title, style, depicts, tags[], source: {theme, part, design, round, commit}, file, added, note}.
Adding the same drawing (same bytes) to the same style twice is refused; nothing here deletes (removal only on the
user's prompt, by hand).
"""
from __future__ import annotations
import argparse, json, re, shutil, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LIB = REPO / "library"
INDEX = LIB / "index.json"
DRAFTS = REPO / "drafts"

STYLES = {   # the starting styles (round AC PLAN.md); more with add-style
    # slug kept from the theme's earlier name (Pearluminium, renamed Skeuopear 2026-12-01): it is the folder, the asset
    # ids and the file paths, and library assets are never moved; only the visible title follows the theme's name
    "pearluminium-objects": ("Skeuopear objects",
                             "Free-standing real objects drawn in code: opaque parts, dark outer rim, light inner rim, "
                             "rich material colours (pressboard, painted metal, paper, wood). The round-3 method."),
    "enamel-tiles": ("Cloisonné enamel tiles",
                     "Gilt rounded-square tile, ivory enamel, the subject in flat enamel colours fenced by gold wire "
                     "(objects/setkit.py). Skeuopear's System Settings set."),
    "merit-badge-patches": ("Merit-badge patches",
                            "Round felt patch, satin-stitched border, the subject stitched on (objects/catkit.py). "
                            "Skeuopear's menu-category set."),
    "printed-pages": ("Printed pages",
                      "A sheet with a turned-down corner printed with what the file holds, the type on a coloured band "
                      "(objects/doc.py). Skeuopear's file-type set."),
    "manila-folders": ("Manila folders",
                       "The approved manila file folder with something on or in it (objects/folder.py manila_into)."),
    "skeuo-round2": ("Skeuomorphic apps (2026-11-13)",
                     "The app icons of 2026-11-13 the user loved (\"some of them are so original … do not delete "
                     "them\"): one real object per app — adding machine, expanding file, lighthouse, CRT, strongbox … "
                     "(Theme Drafts rounds 3–4 of the Apps group)."),
    "cyberpear": ("Cyberpear", "Deep-cyan CRT skin drawings (cybermac repo)."),
}


def _now() -> str:
    return time.strftime("%Y-%m-%d")


def slug(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().replace("—", "-")).strip("-")
    return s[:72].rstrip("-") or "asset"


def load() -> dict:
    if INDEX.exists():
        d = json.loads(INDEX.read_text())
    else:
        d = {"format": 1, "styles": {}, "assets": []}
    for k, (t, desc) in STYLES.items():
        d["styles"].setdefault(k, {"title": t, "description": desc})
    return d


def save(d: dict) -> None:
    LIB.mkdir(parents=True, exist_ok=True)
    d["assets"].sort(key=lambda a: (a["style"], a["title"].lower()))
    tmp = INDEX.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    tmp.replace(INDEX)


def _git_last(path: Path) -> str:
    try:
        r = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%h", "--", str(path)], capture_output=True,
                           text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", str(path)], capture_output=True,
                               text=True).stdout.strip()
        return (r or "uncommitted") + (" + uncommitted changes" if dirty and r else "")
    except (OSError, subprocess.CalledProcessError):
        return ""


def _part(name: str) -> dict:
    man = json.loads((DRAFTS / "manifest.json").read_text())
    for p in man["parts"]:
        if p["part"] == name or p["key"] == name:
            return p
    raise SystemExit(f"no part {name!r} in drafts/manifest.json")


def _add(d: dict, src: Path, style: str, title: str, depicts: str, tags: list[str], note: str, source: dict) -> dict:
    if style not in d["styles"]:
        raise SystemExit(f"unknown style {style!r}; styles: {', '.join(d['styles'])} (or add-style)")
    if not title or re.search(r"\b(part|design)\b\s*[-a-z0-9]*\s*[abcd]\b", title, re.I):
        raise SystemExit(f"title must say what it depicts + its style, not 'part-x design b': {title!r}")
    data = src.read_bytes()
    for a in d["assets"]:
        if a["style"] == style and (LIB / a["file"]).is_file() and (LIB / a["file"]).read_bytes() == data:
            print(f"already in the library: {a['title']} ({a['file']})")
            return a
    base = slug(title)
    aid, n = base, 2
    ids = {a["id"] for a in d["assets"]}
    while aid in ids or (LIB / style / f"{aid}{src.suffix}").exists():
        aid, n = f"{base}-{n}", n + 1
    dst = LIB / style / f"{aid}{src.suffix}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    if dst.read_bytes() != data:
        raise SystemExit(f"copy of {src} is not identical")
    a = {"id": aid, "title": title, "style": style, "depicts": depicts, "tags": tags, "source": source,
         "file": dst.relative_to(LIB).as_posix(), "added": _now(), "note": note}
    d["assets"].append(a)
    print(f"added: {title}  ->  library/{a['file']}")
    return a


def add_from_part(d: dict, part: str, design: str, style: str, title: str, depicts: str = "", tags=None, note: str = "",
                  round_: int | None = None) -> dict:
    p = _part(part)
    if round_ is None:
        rel, rnd, titles = (p.get("files") or {}).get(design), p.get("round"), p.get("titles") or {}
    else:
        h = next((h for h in reversed(p.get("history", [])) if int(h["round"]) == int(round_)), None)
        if h is None:
            raise SystemExit(f"{part}: no round {round_} in its drafts history")
        rel, rnd, titles = h["files"].get(design), h["round"], h.get("titles") or {}
    if not rel or not (DRAFTS / rel).is_file():
        raise SystemExit(f"{part}: no design {design!r}" + (f" in round {round_}" if round_ else ""))
    src = DRAFTS / rel
    tags = list(dict.fromkeys((tags or []) + [p["group"], p["part"]] + p.get("names", [])[:4]))
    source = {"theme": "pear", "part": p["part"], "design": design, "round": rnd, "commit": _git_last(src),
              "drawn_as": titles.get(design, "")}
    return _add(d, src, style, title, depicts or titles.get(design, ""), tags, note, source)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("--part", required=True); a.add_argument("--design", required=True)
    f = sub.add_parser("add-file"); f.add_argument("file")
    for x in (a, f):
        x.add_argument("--style", required=True); x.add_argument("--title", required=True)
        x.add_argument("--depicts", default=""); x.add_argument("--tags", default=""); x.add_argument("--note", default="")
    a.add_argument("--round", type=int)
    s = sub.add_parser("add-style"); s.add_argument("slug"); s.add_argument("--title", required=True)
    s.add_argument("--description", default="")
    sub.add_parser("styles")
    l = sub.add_parser("list"); l.add_argument("--style")
    q = sub.add_parser("search"); q.add_argument("words", nargs="+")
    sub.add_parser("check")
    o = ap.parse_args(argv)
    d = load()
    tags = lambda t: [x.strip() for x in t.split(",") if x.strip()]
    if o.cmd == "add":
        add_from_part(d, o.part, o.design, o.style, o.title, o.depicts, tags(o.tags), o.note, o.round)
        save(d)
    elif o.cmd == "add-file":
        src = Path(o.file).resolve()
        _add(d, src, o.style, o.title, o.depicts, tags(o.tags), o.note,
             {"theme": "", "part": "", "design": "", "round": None, "commit": _git_last(src), "file": str(src)})
        save(d)
    elif o.cmd == "add-style":
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", o.slug):
            raise SystemExit("style slug: lowercase letters, digits, dashes")
        d["styles"].setdefault(o.slug, {"title": o.title, "description": o.description})
        save(d)
    elif o.cmd == "styles":
        for k, v in d["styles"].items():
            n = sum(1 for x in d["assets"] if x["style"] == k)
            print(f"{k:<22} {n:>3}  {v['title']}")
    elif o.cmd in ("list", "search"):
        words = [w.lower() for w in getattr(o, "words", [])]
        for x in d["assets"]:
            hay = " ".join([x["title"], x["style"], x.get("depicts", ""), " ".join(x.get("tags", [])), x.get("note", "")]).lower()
            if (o.cmd == "list" and (not o.style or x["style"] == o.style)) or (words and all(w in hay for w in words)):
                print(f"{x['style']:<22} {x['title']}   [{x['file']}]")
    elif o.cmd == "check":
        bad = [x["file"] for x in d["assets"] if not (LIB / x["file"]).is_file()]
        unk = [x["id"] for x in d["assets"] if x["style"] not in d["styles"]]
        ids = [x["id"] for x in d["assets"]]
        dup = {i for i in ids if ids.count(i) > 1}
        for b in bad:
            print("MISSING", b)
        for u in unk:
            print("UNKNOWN STYLE", u)
        for i in dup:
            print("DUPLICATE ID", i)
        print(f"library: {len(d['assets'])} assets in {len(d['styles'])} styles; {len(bad) + len(unk) + len(dup)} problems")
        return 1 if bad or unk or dup else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
