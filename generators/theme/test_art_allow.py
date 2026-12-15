#!/usr/bin/env python3
"""Guard (round SKEUOPEAR SW2, 2026-12-02): ATELIER-ART-ALLOW.txt names exactly the committed art tools/build.py reads.

Bug it stops returning: Atelier's `ownlook verify` rebuilds this repo in a sandbox with every committed file that is not
plain text ("art": Atelier's own rule, atelier.ownlook.art_kind) taken out, unless ATELIER-ART-ALLOW.txt names it. On
2026-12-02 the list was written by hand (ad0a2e6: the 21 approved sound picks). A newly approved non-text pick (a sound,
a PNG material) that is not added makes the sandboxed build fail or differ, so the gate silently stops vouching; a line
left behind after a pick changes lets a picture the build no longer uses stay in the sandbox for no reason.

How: the working tree (no .git, no build/) is copied once; its tools/build.py runs in a child Python with an audit hook
that records every file opened (builtins/io/os open: PIL, Path.read_bytes, …) and every argument of every subprocess
(ffmpeg, magick, xcursorgen get file paths there). Each recorded path inside the copy, outside build/, is mapped back to
the repo; the committed ones that are art must equal the list's paths. Each missing / extra path is named; a read art file
that is not committed is named too (the sandbox has only committed files).
Not covered: a file a subprocess reads that is not on its command line (an SVG's <image href> to a local file: none in
this repo today, the test checks the SVGs it saw for one); the other theme repos (each has its own list).

    TMPDIR=~/.cache/<dir> heavy-run python3 tools/theme/test_art_allow.py    exit 0 equal, 1 a difference (each named)
Needs the Atelier checkout (~/Claude/Software Projects/atelier) for art_kind: missing = FAIL, never a skip. One build (~40 s).
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ATELIER = Path.home() / "Claude/Software Projects/atelier"
ALLOW = "ATELIER-ART-ALLOW.txt"

# Runs inside the child: record opened paths and subprocess arguments, then run tools/build.py as __main__.
CHILD = r"""
import os, sys, runpy
log = open(sys.argv[1], "w")
def hook(ev, args):
    if ev == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        log.write("open\t" + os.fsdecode(args[0]) + "\n")
    elif ev == "subprocess.Popen":
        cwd = os.fsdecode(args[2]) if args[2] else os.getcwd()
        for a in (args[1] if isinstance(args[1], (list, tuple)) else [args[1]]):
            if isinstance(a, (str, bytes, os.PathLike)):
                log.write("arg\t" + cwd + "\t" + os.fsdecode(a) + "\n")
    elif ev == "os.exec":
        log.write("arg\t" + os.getcwd() + "\t" + os.fsdecode(args[0]) + "\n")
sys.addaudithook(hook)
sys.argv = [sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
_HREF = re.compile(rb"""(?:xlink:)?href\s*=\s*["']([^"'#][^"']*)["']""")


def art_kind_fn():
    if not (ATELIER / "atelier/ownlook.py").is_file():
        raise SystemExit(f"FAIL no Atelier checkout at {ATELIER}: art_kind (what the gate calls art) comes from there")
    sys.path.insert(0, str(ATELIER))
    from atelier.ownlook import art_kind
    return art_kind


def allow_list() -> dict[str, int]:
    out = {}
    for n, line in enumerate((ROOT / ALLOW).read_text().splitlines(), 1):
        if line.strip() and not line.lstrip().startswith("#"):
            out[line.partition("|")[0].strip()] = n
    return out


def reads(src: Path, log: Path) -> set[str]:
    """Paths (relative to the copy) of files the build read, outside build/ (and the interpreter's own __pycache__)."""
    seen = set()
    for line in log.read_text(errors="replace").splitlines():
        kind, _, rest = line.partition("\t")
        if kind == "open":
            p = Path(rest)
        else:
            cwd, _, a = rest.partition("\t")
            a = a.split("=", 1)[1] if a.startswith("-") and "=" in a else a      # --opt=path
            a = a.split(":", 1)[1] if re.match(r"^[A-Za-z0-9]{2,8}:/", a) else a  # magick's png:/path
            p = Path(a) if os.path.isabs(a) else Path(cwd) / a
        try:
            rel = p.resolve().relative_to(src.resolve())
        except (ValueError, OSError):
            continue
        if rel.parts and rel.parts[0] != "build" and "__pycache__" not in rel.parts and (src / rel).is_file():
            seen.add(rel.as_posix())
    for rel in list(seen):                    # an SVG a subprocess renders could pull in a local picture by href
        if rel.endswith(".svg"):
            for h in _HREF.findall((src / rel).read_bytes()):
                h = os.fsdecode(h)
                if not re.match(r"^[a-z]+:", h) and ((src / rel).parent / h).is_file():
                    seen.add(((src / rel).parent / h).resolve().relative_to(src.resolve()).as_posix())
    return seen


def main() -> int:
    art_kind = art_kind_fn()
    tracked = set(subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True)
                  .stdout.splitlines())
    allow = allow_list()
    with tempfile.TemporaryDirectory(prefix="skeuopear-artallow-") as td:
        src, log = Path(td) / "src", Path(td) / "reads.log"
        shutil.copytree(ROOT, src, symlinks=True, ignore=shutil.ignore_patterns(".git", "build", "__pycache__"))
        r = subprocess.run([sys.executable, "-c", CHILD, str(log), str(src / "tools/build.py")],
                           capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        if r.returncode != 0:
            print(f"FAIL the build did not finish (rc {r.returncode}):\n{r.stdout[-2000:]}{r.stderr[-2000:]}")
            return 1
        read = reads(src, log)
        art = {rel: k for rel in read if (k := art_kind((src / rel).read_bytes()))}
    bad = [f"{rel}: the build reads it ({art[rel]}) but it is not committed (the gate's sandbox has only committed files)"
           for rel in sorted(art.keys() - tracked)]
    bad += [f"{rel}: the build reads it ({art[rel]}) but {ALLOW} does not name it" for rel in sorted((art.keys() & tracked) - allow.keys())]
    for rel in sorted(allow.keys() - art.keys()):
        why = ("not a tracked file" if rel not in tracked else
               "the build does not read it" if rel not in read else "it is plain text, not art")
        bad.append(f"{rel}: in {ALLOW} line {allow[rel]}, but {why}")
    for b in bad:
        print("FAIL", b)
    print(f"{'ok  ' if not bad else 'FAIL'} {ALLOW}: {len(allow)} lines, build read {len(read)} repo files, {len(art)} of them art, "
          f"{len(bad)} difference(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
