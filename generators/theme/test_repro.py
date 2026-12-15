#!/usr/bin/env python3
"""Guard (round SKEUOPEAR SW, 2026-12-02): two builds of the same source are byte-identical, file by file.

Bug it stops returning: ImageMagick stamped every wallpaper PNG with the clock and the SVG's mtime (tIME + date:* chunks)
and ffmpeg gave every .oga a random Ogg serial number, so two builds of one commit differed in bytes with the same pixels
and audio. Atelier's `ownlook why` vouches a folder only when it is an exact copy of a build it verified, so
wallpapers/Skeuopear and sounds/Skeuopear were never vouched (SV4 FOUND), and the Mac mini's build could not be compared.

How: the working tree (no .git, no build/) is copied twice; in the second copy every file's mtime is set to a fixed
other time (as a fresh checkout in Atelier's sandbox or on another machine has). Each copy runs its own tools/build.py,
then every path of the two build/ folders is compared: presence, kind (file / link / folder), link target, bytes.
Each difference is named; there is no "strip the metadata afterwards" step to hide one (fix it where the file is made).
Not covered: other machines' tool versions (ImageMagick, librsvg, ffmpeg, libvorbis, Pillow) — build there and compare.

    TMPDIR=~/.cache/<dir> heavy-run python3 tools/theme/test_repro.py    exit 0 identical, 1 a difference (each named)
Two full builds (~40 s each) and ~150 MB of temp space; TMPDIR away from a small /tmp.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OTHER_MTIME = 1_000_000_000          # 2001-09-09: any time no checkout has


def copy_tree(dst: Path, mtime: int | None):
    shutil.copytree(ROOT, dst, symlinks=True, ignore=shutil.ignore_patterns(".git", "build", "__pycache__"),
                    copy_function=shutil.copyfile)
    if mtime is not None:
        for d, dirs, files in os.walk(dst):
            for n in files + dirs:
                os.utime(Path(d) / n, (mtime, mtime), follow_symlinks=False)


def entries(build: Path) -> dict[str, tuple]:
    out = {}
    for d, dirs, files in os.walk(build):
        for n in dirs + files:
            p = Path(d) / n; rel = str(p.relative_to(build))
            if p.is_symlink():
                out[rel] = ("link", os.readlink(p))
            elif p.is_dir():
                out[rel] = ("folder",)
            else:
                out[rel] = ("file", p.read_bytes())
    return out


def differences(a: Path, b: Path) -> list[str]:
    ea, eb = entries(a), entries(b)
    bad = [f"{r}: only in the first build" for r in sorted(ea.keys() - eb.keys())]
    bad += [f"{r}: only in the second build" for r in sorted(eb.keys() - ea.keys())]
    for r in sorted(ea.keys() & eb.keys()):
        x, y = ea[r], eb[r]
        if x[0] != y[0]:
            bad.append(f"{r}: {x[0]} in one build, {y[0]} in the other")
        elif x != y:
            bad.append(f"{r}: " + ("link target differs" if x[0] == "link" else
                                   f"bytes differ ({len(x[1])} vs {len(y[1])} bytes)"))
    return bad


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="skeuopear-repro-") as td:
        copies = []
        for i, mtime in ((1, None), (2, OTHER_MTIME)):
            src = Path(td) / f"src{i}"
            copy_tree(src, mtime)
            r = subprocess.run([sys.executable, str(src / "tools/build.py")], capture_output=True, text=True)
            if r.returncode != 0 or not (src / "build").is_dir():
                print(f"FAIL build {i} did not finish (rc {r.returncode}):\n{r.stdout[-2000:]}{r.stderr[-2000:]}")
                return 1
            copies.append(src / "build")
        bad = differences(*copies)
        n = len(entries(copies[0]))
    for b in bad:
        print("FAIL", b)
    print(f"{'ok  ' if not bad else 'FAIL'} two builds: {n} paths, {len(bad)} differ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
