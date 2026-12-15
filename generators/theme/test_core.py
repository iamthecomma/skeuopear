#!/usr/bin/env python3
"""Guards for the build's inputs (round SKEUOPEAR SD). Run: python3 tools/theme/test_core.py  (exit 0 = all pass)
1. a missing token stops the build (TokenError), a token reference is followed;
2. an approved pick naming an ADDED option (review.json items[key]["extra"]) resolves to its file;
3. an approved pick with no file stops the build (PickError) - and build.py exits non-zero on it;
4. the real repo: every approved pick resolves (what build.py will make)."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))
from theme.core import Tokens, Picks, TokenError, PickError   # noqa: E402

fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def fake_repo(td: Path, items: dict, parts: list) -> Path:
    (td / "drafts").mkdir(parents=True); (td / "selection").mkdir()
    (td / "drafts/manifest.json").write_text(json.dumps({"parts": parts}))
    (td / "selection/review.json").write_text(json.dumps({"items": items}))
    return td


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    tok = td / "tokens.json"
    tok.write_text(json.dumps({"color": {"accent": {"face": ["#111111", "#222222"]}, "topbar": {"open_item": "color.accent.face"}}}))
    T = Tokens(tok)
    check("token reference followed", T("color.topbar.open_item") == ["#111111", "#222222"])
    try:
        T("color.dock.stops"); check("missing token raises", False)
    except TokenError:
        check("missing token raises", True)

    repo = fake_repo(td / "r", {
        "icons:x": {"pick": "d", "status": "approve", "extra": {"d": {"in": "pear", "rel": "library/x.svg", "file": "~/nowhere/x.svg"}}},
        "icons:y": {"pick": "d", "status": "approve", "extra": {"d": {"in": "pear", "rel": "library/gone.svg", "file": "~/nowhere/gone.svg"}}},
        "icons:z": {"pick": "e", "status": "approve"},
        "icons:w": {"pick": "a", "status": "", "extra": {}},
    }, [{"key": f"icons:{k}", "kind": "icons", "part": k, "names": [k], "files": {"a": f"icons/{k}/a.svg"}} for k in "xyzw"])
    (repo / "library").mkdir(); (repo / "library/x.svg").write_text("<svg/>")
    P = Picks(repo)
    got = P.approved(P.parts["icons:x"])
    check("extra pick resolves to its file (rel inside the repo)", got is not None and got[1] == repo / "library/x.svg")
    check("unapproved part is None", P.approved(P.parts["icons:w"]) is None)
    for k, why in (("icons:y", "extra file gone"), ("icons:z", "pick names no option")):
        try:
            P.approved(P.parts[k]); check(f"approved pick with no file raises ({why})", False)
        except PickError:
            check(f"approved pick with no file raises ({why})", True)

    # build.py on a copy of the repo with one fake approved pick that has no file: must exit non-zero, before any part
    # writes outside its build/ (it never installs here)
    cp = td / "copy"
    shutil.copytree(ROOT, cp, ignore=shutil.ignore_patterns("build", ".git", "library", "__pycache__", "art"))
    (cp / "art").mkdir()
    rv = json.loads((cp / "selection/review.json").read_text())
    first_icon = next(p for p in json.loads((cp / "drafts/manifest.json").read_text())["parts"] if p["kind"] == "icons")
    rv["items"][first_icon["key"]] = {"pick": "q", "status": "approve", "extra": {"q": {"in": "pear", "rel": "library/none.svg"}}}
    (cp / "selection/review.json").write_text(json.dumps(rv))
    r = subprocess.run([sys.executable, str(cp / "tools/build.py")], capture_output=True, text=True,
                       env={**os.environ, "QT_QPA_PLATFORM": "offscreen"}, timeout=900)
    check("build.py exits non-zero on an approved pick with no file", r.returncode != 0 and "approved pick 'q'" in r.stderr)

# 4. the real repo
P = Picks(ROOT)
bad = []
for p in P.manifest["parts"]:
    try:
        P.approved(p)
    except PickError as e:
        bad.append(str(e))
check(f"every approved pick in this repo resolves ({len(bad)} bad)", not bad)
for b in bad:
    print("     ", b)
sys.exit(1 if fails else 0)
