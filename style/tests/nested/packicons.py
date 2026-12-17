#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R3D: test icon theme with the Skeuopear pack's OWN pieces that Dolphin's window shows, written by the same code the
theme build uses (generators/theme/parts/icons.py): the Finder sidebar symbols (sidebar.write, approved + glyph names,
plus the pending Recent Locations drawing for the preview) and the pixel-hinted 22 px toolbar glyphs (toolbar_glyphs).
    packicons.py OUT_ICONS_DIR  → OUT_ICONS_DIR/SkPack (inherits breeze-dark); prints the theme name
The full theme build is not run here (its pipeline needs the image's inputs); folders/mimetypes stay Breeze's."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "generators"))
from theme import sidebar, toolbar_glyphs  # noqa: E402
from theme.parts.icons import section  # noqa: E402
out = pathlib.Path(sys.argv[1]) / "SkPack"
dirs = [sidebar.write(out, include_new=True, also_approved=True)] + toolbar_glyphs.write(out)
lines = ["[Icon Theme]", "Name=SkPack", "Inherits=breeze-dark,hicolor", "FollowsColorScheme=true", "Directories=" + ",".join(dirs), ""]
for d in dirs:
    lines += section(d)
(out / "index.theme").write_text("\n".join(lines))
print("SkPack")
