#!/usr/bin/env python3
"""Guard (round SKEUOPEAR SH): the theme builds from the repos alone, never from what another project INSTALLED here.
Bug it stops returning: colors.py / plasma.py / icons.py read Mountain Lion's installed files from ~/.local/share, so a fresh
machine crashed (colours, Plasma style) or silently built a different icon theme. Run: python3 tools/theme/test_fresh.py
1. lint: no theme module names a path under the home folder except core.PROJECTS (sibling repos) and core's extra-pick
   files (written by Atelier); no '.local/share' / '.config' string outside docstrings;
2. a missing sibling repo is a SourceError, not a skip;
3. colors, plasma and icons built with HOME = an empty folder (only the sibling repos linked in) are byte-identical to the
   same parts built with the real HOME."""
import ast, filecmp, os, site, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))
from theme import core   # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
    if not cond:
        fails.append(name)


# 1. lint
def home_reads(f: Path) -> list[str]:
    tree = ast.parse(f.read_text())
    docs = {id(n.body[0].value) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)
            and isinstance(n.body[0].value, ast.Constant)}
    bad = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs \
                and (".local/share" in n.value or ".config/" in n.value):
            bad.append(f"line {n.lineno}: {n.value[:50]!r}")
        if isinstance(n, ast.Attribute) and n.attr in ("home", "expanduser") and f.name != "core.py":
            bad.append(f"line {n.lineno}: .{n.attr}")
    return bad


mods = [p for p in sorted((HERE).glob("*.py")) + sorted((HERE / "parts").glob("*.py")) if not p.name.startswith("test_")]
for m in mods:
    bad = home_reads(m)
    check(f"lint {m.relative_to(ROOT)}: no home-folder input", not bad, "; ".join(bad))

# 2. missing sibling = loud
saved = core.PROJECTS
with tempfile.TemporaryDirectory() as td:
    core.PROJECTS = Path(td)
    try:
        core.sibling("fedora-mac-desktop"); check("missing sibling repo raises SourceError", False)
    except core.SourceError:
        check("missing sibling repo raises SourceError", True)
core.PROJECTS = saved

# 3. empty HOME = same output
RUN = r"""
import sys; from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/tools")
from theme.core import Ctx, Tokens, Picks
from theme.parts import colors, plasma, icons
root, out = Path(sys.argv[1]), Path(sys.argv[2])
ctx = Ctx(root=root, build=out, T=Tokens(root / "design/tokens.json"), picks=Picks(root), id="Skeuopear", name="Skeuopear",
          desc="d", version="0", license="l", authors=[])
for p in (colors, plasma, icons):
    p.build(ctx)
"""


def tree_same(a: Path, b: Path) -> list[str]:
    c = filecmp.dircmp(a, b); out = c.left_only + c.right_only + c.diff_files + c.funny_files
    # dircmp compares by stat signature first; re-check content byte by byte
    out += [f for f in c.same_files if not filecmp.cmp(a / f, b / f, shallow=False)]
    for s in c.common_dirs:
        out += [f"{s}/{x}" for x in tree_same(a / s, b / s)]
    return out


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    fake = td / "home"; (fake / "Claude/Software Projects").mkdir(parents=True)
    for name in ("fedora-mac-desktop", "skeuo-library"):
        (fake / "Claude/Software Projects" / name).symlink_to(core.PROJECTS / name)
    outs = {}
    for label, home in (("live", os.environ["HOME"]), ("empty", str(fake))):
        outs[label] = td / label
        # python packages stay where they are (numpy is a --user install here): only the THEME state must not leak in
        env = dict(os.environ, HOME=home, PYTHONPATH=os.pathsep.join(filter(None, [site.getusersitepackages(),
                                                                                      os.environ.get("PYTHONPATH")])))
        r = subprocess.run([sys.executable, "-c", RUN, str(ROOT), str(outs[label])], env=env, capture_output=True, text=True)
        check(f"colors+plasma+icons build with {label} HOME", r.returncode == 0, r.stderr.strip()[-300:])
    if not fails:
        diff = tree_same(outs["live"], outs["empty"])
        check("empty HOME output byte-identical to live HOME output", not diff, ", ".join(diff[:5]))

print(f"{len(fails)} FAIL" if fails else "all pass")
sys.exit(1 if fails else 0)
