#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R3K: real Konsole with the shipped profiles (style/data/konsole), fresh config, no compositor: Qt's minimal platform
# dumps each window flush to PNG (QT_DEBUG_BACKINGSTORE, as minimal.sh). Window contents only (no title bar).
#   konsole_profiles.sh <outdir>   -> outdir/musgo.png (konsole --profile "Skeuopear Musgo": real ls --color, real git diff,
#                                     the 16 ANSI colours), outdir/default.png (plain `konsole`: must be graphite Skeuopear),
#                                     outdir/default-profile.txt (kreadconfig6 konsolerc DefaultProfile in the fresh config)
# Widget style Fusion (the Skeuopear style plugin need not be built); only fonts are linked from ~/.local/share/fonts.
# Nothing of the user's config is read or written; own bus + own scope (tests/lib/own-scope.sh), kills nothing else.
set -u
source "$(dirname "$0")/../../tests/lib/own-scope.sh"; own_scope "$@"
[ -z "${R3K_OWN_BUS:-}" ] && exec env R3K_OWN_BUS=1 dbus-run-session -- "$0" "$@"
out=$(realpath -m "$1"); REPO=$(cd "$(dirname "$0")/../.." && pwd); mkdir -p "$out" "$HOME/.cache/skeuo-konsole"
cfg=$(mktemp -d -p "$HOME/.cache/skeuo-konsole" kp.XXXX); trap 'rm -rf "$cfg"' EXIT
mkdir -p "$cfg"/{config,data/konsole,cache,home/project}
[ -d "$HOME/.local/share/fonts" ] && ln -s "$HOME/.local/share/fonts" "$cfg/data/fonts"
cp "$REPO"/style/data/konsole/*.profile "$REPO"/style/data/konsole/*.colorscheme "$cfg/data/konsole/"
cp "$REPO/style/data/konsole/konsolerc" "$cfg/config/konsolerc"
# a tiny repo with one change, so `git diff` is real
( cd "$cfg/home/project" && git init -q && printf 'name = "demo"\nsize = 12\ncolour = "graphite"\n' > settings.toml &&
  echo '# Demo' > README.md && mkdir -p src && echo 'print("hi")' > src/main.py && chmod +x src/main.py && ln -s README.md LINK &&
  git -c user.name=demo -c user.email=demo@example.invalid add -A && git -c user.name=demo -c user.email=demo@example.invalid commit -qm init &&
  printf 'name = "demo"\nsize = 14\ncolour = "musgo"\ntabs = true\n' > settings.toml ) >/dev/null
cat > "$cfg/demo.sh" <<'DEMO'
sleep 2; cd "$HOME/project"; clear; PS1='\[\e[32m\]demo\[\e[0m\]:\[\e[34m\]\w\[\e[0m\]$ '
echo "$ ls -la --color"; ls -la --color=always; echo "$ git diff"; git -c color.ui=always --no-pager diff; echo
for i in 0 1 2 3 4 5 6 7; do printf "\e[3${i}m ███ \e[0m"; done; echo
for i in 0 1 2 3 4 5 6 7; do printf "\e[9${i}m ███ \e[0m"; done; echo
printf "\e[1mbold\e[0m normal \e[2mfaint\e[0m  \e[30;41m CPU \e[30;42m MEM \e[30;43m SWP \e[30;44m NET \e[0m\n"; exec bash --norc
DEMO
export XDG_DATA_HOME=$cfg/data XDG_CONFIG_HOME=$cfg/config XDG_CACHE_HOME=$cfg/cache
HOME=$cfg/home kreadconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile > "$out/default-profile.txt"
shot() {  # shot <name> konsole-args...
  local name=$1; shift; local d="$cfg/shots/$name"; mkdir -p "$d"
  ( cd "$d" && HOME=$cfg/home QT_QPA_PLATFORM=minimal:fontconfig QT_DEBUG_BACKINGSTORE=1 QT_STYLE_OVERRIDE=Fusion \
      timeout 14 konsole --separate --hide-toolbars --hide-menubar "$@" -e bash "$cfg/demo.sh" -qwindowgeometry 900x560 \
      >"$out/$name.log" 2>&1 )
  local best; best=$(python3 -I - "$d" <<'PY'
import sys, glob, os
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + '/*.png'), key=os.path.getmtime)
if fs:
    big = max(Image.open(f).size[0] * Image.open(f).size[1] for f in fs)
    print([f for f in fs if Image.open(f).size[0] * Image.open(f).size[1] == big][-1])
PY
)
  if [ -n "$best" ]; then cp "$best" "$out/$name.png"; echo "$name <- $(basename "$best") ($(ls "$d" | wc -l) flushes)"; else echo "$name: no flush"; fi
}
shot musgo --profile "Skeuopear Musgo"
shot default
