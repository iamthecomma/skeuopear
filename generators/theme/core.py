"""Skeuopear build core: the token reader, the pick resolver and the context every part module gets.
Purpose: one place where build inputs are read and checked, so no part reads tokens.json or review.json on its own.
Owner: round SKEUOPEAR (aluminium-theme). Holds: nothing of its own; reads design/tokens.json, drafts/manifest.json,
  selection/review.json.
Invariants: a token that is missing is an error (TokenError), never a default; an APPROVED pick that resolves to no file
  is an error (PickError), never a skip; colour references ("color.accent.face") are resolved here, once.
Never: writes outside ctx.build; edits review.json (the user's record, written by Atelier).
Extend by: a new part = a module in tools/theme/parts/ (see parts/__init__.py for the contract).
Tested by: tools/theme/test_core.py (missing token, extra pick, approved pick with no file).
"""
from __future__ import annotations
import json, os, re
from dataclasses import dataclass, field
from pathlib import Path

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


class TokenError(KeyError):
    pass


class PickError(RuntimeError):
    pass


class SourceError(RuntimeError):
    """A build input that lives in a sibling repo (fedora-mac-desktop, skeuo-library) is missing."""


# Sibling repos the build reads (never their INSTALLED output in ~/.local/share: a build must not depend on what another
# project happens to have installed on this machine). Same folder on every machine (CLAUDE.md layout).
PROJECTS = Path.home() / "Claude/Software Projects"


def sibling(name: str) -> Path:
    """The checkout of sibling repo `name`; SourceError when it is not there (fresh machine: clone it first)."""
    p = PROJECTS / name
    if not (p / ".git").exists():
        raise SourceError(f"the build needs a {name} checkout at {p}: "
                          f"git clone '~/Claude/Project Archive/{name}/repo.git' '{p}'")
    return p


class Tokens:
    """Read-only view of design/tokens.json. T("color.topbar.stops") -> value; a string value that names another token
    path ("color.accent.face") is followed. Keys starting with '_' and 'src' are notes, never values."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text())

    def __call__(self, dotted: str):
        v = self.data
        for k in dotted.split("."):
            if not isinstance(v, dict) or k not in v or k.startswith("_"):
                raise TokenError(f"{self.path.name} has no {dotted!r} (stopped at {k!r}): add it there with its src, never a default in code")
            v = v[k]
        if isinstance(v, str) and re.fullmatch(r"(color|size|radius|shadow|font|texture)(\.[\w-]+)+", v):
            return self(v)
        return v

    def rgb(self, dotted: str) -> tuple[int, int, int]:
        return hex_rgb(self(dotted))


def hex_rgb(h: str) -> tuple[int, int, int]:
    if not HEX.match(h):
        raise TokenError(f"not a #rrggbb colour: {h!r}")
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Picks:
    """The user's picks (selection/review.json) over the drafts (drafts/manifest.json).
    A part's options are its own drawings (manifest "files") plus the ones the user ADDED from other drawings in Atelier
    (items[key]["extra"][letter] = {in, rel, file, hash, from, added}; Atelier 0.21.0, reader atelier/themes/drafts.py
    Drafts.options()). Found by "rel" inside this repo first (survives a moved repo folder), else "file"."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.manifest = json.loads((self.root / "drafts/manifest.json").read_text())
        self.items = json.loads((self.root / "selection/review.json").read_text()).get("items", {})
        self.parts = {p["key"]: p for p in self.manifest.get("parts", [])}

    def item(self, key: str) -> dict:
        return self.items.get(key, {})

    def options(self, part: dict) -> dict[str, Path | None]:
        out: dict[str, Path | None] = {v: self.root / "drafts" / rel for v, rel in part.get("files", {}).items()}
        for v, x in (self.item(part["key"]).get("extra") or {}).items():
            if v in out:
                continue
            cands = []
            if x.get("in") == "pear" and x.get("rel"):
                cands.append(self.root / x["rel"])
            if x.get("file"):
                cands.append(Path(os.path.expanduser(x["file"])))
            out[v] = next((c for c in cands if c.is_file()), None)
        return out

    def approved(self, part: dict) -> tuple[str, Path] | None:
        """(letter, file) of the approved pick, None when the part is not approved. An approved pick that names no option,
        or whose file is gone, raises PickError: the user approved something the build cannot make."""
        it = self.item(part["key"])
        if it.get("status") != "approve":
            return None
        v = it.get("pick") or ""
        opts = self.options(part)
        if v not in opts:
            raise PickError(f"{part['key']}: approved pick {v!r} is not one of its options ({', '.join(sorted(opts)) or 'none'})")
        f = opts[v]
        if f is None or not f.is_file():
            raise PickError(f"{part['key']}: approved pick {v!r} has no file ({f or (self.item(part['key']).get('extra') or {}).get(v)})")
        return v, f

    def of_kind(self, kind: str) -> list[dict]:
        return [p for p in self.manifest.get("parts", []) if p["kind"] == kind]


@dataclass
class Ctx:
    root: Path
    build: Path                 # mirrors ~/.local/share (and _config/ mirrors ~/.config)
    T: Tokens
    picks: Picks
    id: str
    name: str
    desc: str
    version: str
    license: str
    authors: list
    notes: list = field(default_factory=list)      # lines the build prints at the end (what was made, what was left out)
    defaults: list = field(default_factory=list)   # ('[file][Group]', {key: value}) for the lnf package's contents/defaults

    def out(self, rel: str) -> Path:
        p = self.build / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        return p
