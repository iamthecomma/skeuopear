#!/usr/bin/env python3
"""Refresh the vendored base colour scheme (vendor/base-dark.colors) from the pinned private generator.
Purpose: public CI cannot read the private sibling repo, so its output at ONE pinned commit (theme/parts/_mlbase.PIN)
  is kept here as data (colour values only, no artwork). Run by hand when PIN moves; review the diff; commit.
    python3 generators/vendor/refresh.py --repo <path to the private repo or its bare repo.git>
"""
import argparse, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from theme.parts import _mlbase  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
a = ap.parse_args()
git = ["git", f"--git-dir={a.repo}"] if a.repo.rstrip("/").endswith(".git") else ["git", "-C", a.repo]
src = subprocess.run(git + ["show", f"{_mlbase.PIN}:{_mlbase.GEN['colors']}"], capture_output=True, check=True).stdout
with tempfile.TemporaryDirectory() as td:
    (Path(td) / "gen.py").write_bytes(src)
    subprocess.run([sys.executable, "-I", str(Path(td) / "gen.py"), str(Path(td) / "out")], check=True, capture_output=True)
    text = (Path(td) / "out" / _mlbase.ML_COLORS).read_text()
lines = [l for l in text.splitlines() if not l.startswith("#")]
lines = ["ColorScheme=base-dark" if l.startswith("ColorScheme=") else "Name=base-dark" if l.startswith("Name=") else l
         for l in lines]
(HERE / "base-dark.colors").write_text(
    f"# Base colour scheme (colour values only), generated at pinned commit {_mlbase.PIN[:12]} by vendor/refresh.py.\n"
    "# Do not edit: theme/parts/colors.py sets every role the tokens define over these values.\n" + "\n".join(lines) + "\n")
print("wrote", HERE / "base-dark.colors")
