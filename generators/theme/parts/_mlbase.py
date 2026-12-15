"""Mountain Lion's generated bases, made from the source instead of read from another project's install.
Purpose: colors.py and plasma.py start from Mountain Lion Dark's colour scheme / Plasma style (original, code-drawn art).
  They are produced here by fedora-mac-desktop's own generators at ONE pinned commit, so a build from the repos alone (a
  fresh machine, the Mac mini) gives the same files as here, and a change to Mountain Lion reaches Skeuopear only when
  PIN is moved on purpose.
Owner: round SKEUOPEAR (aluminium-theme). Holds: PIN and the generator paths.
Invariants: never reads ~/.local/share; a missing checkout or commit is a SourceError (build stops), never a fallback.
Moving PIN: `git -C fedora-mac-desktop log -1 --format=%H -- <GEN paths>`, rebuild, look at the diff of build/.
Tested by: tools/theme/test_fresh.py.
"""
import os, subprocess, sys, tempfile
from pathlib import Path
from ..core import SourceError, sibling

REPO = "fedora-mac-desktop"
PIN = "ec78b92a4e3a2e52575a7c00f1ffff21f2c23103"   # last commit touching either generator (2026-11-11); its output =
                                                   # the Mountain Lion files installed on the MacBook (cmp 2026-12-01)
GEN = {"colors": "themes/colors/make_colors.py", "plasma": "themes/plasma/make_plasma_theme.py"}
ML_COLORS = "FedoraMountainLionDark.colors"         # the generator's file name for the dark scheme
PLASMA_BASE = "FedoraMountainLionDark"              # the generator's folder for the dark Plasma style
VENDOR = Path(__file__).resolve().parents[2] / "vendor"   # generators/vendor: outputs at PIN kept as data (public CI)


def base_colors() -> str:
    """The base colour scheme at PIN, from the vendored copy (vendor/refresh.py makes it). Missing = SourceError."""
    f = VENDOR / "base-dark.colors"
    if not f.is_file():
        raise SourceError(f"{f} missing: run generators/vendor/refresh.py --repo <private repo>")
    return f.read_text()


def generate(kind: str, out: Path) -> Path:
    """The pinned generator's output for `kind` in `out` (returns `out`). The Plasma style comes from the vendored copy
    (vendor/plasma-base, made by vendor/refresh.py at PIN) when it is there, so public CI needs no private checkout."""
    if kind == "plasma" and (VENDOR / "plasma-base/metadata.json").is_file():
        import shutil
        shutil.copytree(VENDOR / "plasma-base", out / PLASMA_BASE, ignore=shutil.ignore_patterns("VENDORED.txt"))
        return out
    repo = sibling(REPO)
    got = subprocess.run(["git", "-C", str(repo), "show", f"{PIN}:{GEN[kind]}"], capture_output=True)
    if got.returncode:
        raise SourceError(f"{REPO} at {repo} lacks {PIN[:7]}:{GEN[kind]} (git -C '{repo}' fetch): "
                          f"{got.stderr.decode().strip()}")
    env = {k: v for k, v in os.environ.items() if k != "METAL"}   # make_plasma_theme.py's look switch: Skeuopear's
                                                                     # base is its default, whatever the shell says
    with tempfile.TemporaryDirectory() as td:
        script = Path(td) / Path(GEN[kind]).name
        script.write_bytes(got.stdout)
        run = subprocess.run([sys.executable, str(script), str(out)], capture_output=True, text=True, env=env)
    if run.returncode:
        raise SourceError(f"{GEN[kind]} at {PIN[:7]} failed: {run.stderr.strip()[-500:]}")
    return out
