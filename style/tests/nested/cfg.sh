#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1E: fresh config + demo home for one style variant (sourced by run.sh and minimal.sh). Needs: v, out, HERE, REPO.
# Sets cfg (temp dir, caller removes it) and exports the app environment. Nothing of the user's is read or written.
C=$HOME/.cache/R1E; D=$HOME/.cache/R1D
PREFIX=${SKEUOPEAR_STYLE_PREFIX:-$C/prefix}; FONTS=${SKEUOPEAR_FONTS:-$C/fonts}
mkdir -p "$out"; cfg=$(mktemp -d -p "$C" nest.XXXX)
mkdir -p "$cfg/config" "$cfg/data/color-schemes" "$cfg/cache" "$cfg/home"
ln -s "$FONTS" "$cfg/data/fonts"
# demo home: the folders a fresh account has, a few files (nothing of the user's)
for d in Desktop Documents Downloads Music Pictures Videos Projects; do mkdir -p "$cfg/home/$d"; done
for f in "Budget 2027.ods" "Letter to the bank.odt" "Notes.txt" "Trip plan.pdf" "Holiday.jpg" "Song.ogg" "Report.md" "setup.sh"; do
  echo demo > "$cfg/home/Documents/$f"; done
# no disks or mounts of this machine in the Places panel: Solid's fake backend with an empty machine
printf '<?xml version="1.0"?>\n<machine>\n</machine>\n' > "$cfg/fakehw.xml"; export SOLID_FAKEHW=$cfg/fakehw.xml
mkdir -p "$cfg/home/Documents/Archive" "$cfg/home/Documents/Recipes"
if [ "${v%%-*}" = skeuopear ]; then
  side=A; [ "$v" = skeuopear-c ] && { side=C; export ONLY=dolphin; }
  itheme=$(python3 "$HERE/sideicons.py" $side "$cfg/data/icons")
  # R3D: skeuopear-pack = the pack's own sidebar symbols + toolbar glyphs (packicons.py); minimal.sh points the places at them
  [ "$v" = skeuopear-pack ] && { itheme=$(python3 "$HERE/packicons.py" "$cfg/data/icons"); export ONLY=dolphin; }
  cp "$REPO/style/data/SkeuopearDark.colors" "$cfg/data/color-schemes/"; scheme=$REPO/style/data/SkeuopearDark.colors
  { echo "[General]"; echo "ColorScheme=SkeuopearDark"; echo "font=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    echo "fixed=Ubuntu Mono,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"; echo "menuFont=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    echo "toolBarFont=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"; echo "smallestReadableFont=Ubuntu,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    echo "[Icons]"; echo "Theme=$itheme"; echo "[KDE]"; echo "widgetStyle=Skeuopear"; sed -n '/^\[Colors:/,$p' "$scheme"; } > "$cfg/config/kdeglobals"
  mkdir -p "$cfg/config/fontconfig/conf.d"; cp "$REPO"/style/data/fontconfig/*.conf "$cfg/config/fontconfig/conf.d/"
  mkdir -p "$cfg/data/konsole"; cp "$REPO"/style/data/konsole/* "$cfg/data/konsole/"
  cp "$REPO/style/data/konsole/konsolerc" "$cfg/config/konsolerc"
  python3 "$REPO/style/tools/gen_dolphin.py" "$cfg/dolphin" >/dev/null && cp "$cfg/dolphin/dolphinrc" "$cfg/config/" && cp -r "$cfg/dolphin/kxmlgui5" "$cfg/data/" && { echo; cat "$cfg/dolphin/kdeglobals"; } >> "$cfg/config/kdeglobals"
  printf '[org.kde.kdecoration2]\nlibrary=org.kde.skeuopear\ntheme=\n' > "$cfg/config/kwinrc"; style=Skeuopear
else
  { echo "[General]"; echo "ColorScheme=BreezeDark"; echo "[Icons]"; echo "Theme=breeze-dark"; echo "[KDE]"; echo "widgetStyle=Breeze"
    sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors; } > "$cfg/config/kdeglobals"
  printf '[org.kde.kdecoration2]\nlibrary=org.kde.breeze\ntheme=Breeze\n' > "$cfg/config/kwinrc"; style=Breeze
fi
# Konsole: 26.08 always opens its default session after --tabs-from-file, so the demo runs in that default tab
# (test profile Command, title via -p LocalTabTitleFormat) and the file holds only the background tab.
cat > "$cfg/demo.sh" <<'DEMO'
sleep 3; cd "$HOME/Documents"; clear; ls -lAgG --color=always; echo
for i in 0 1 2 3 4 5 6 7; do printf "\e[3${i}m ███ \e[0m"; done; echo
for i in 0 1 2 3 4 5 6 7; do printf "\e[9${i}m ███ \e[0m"; done; echo
printf "\n\e[1mbold\e[0m normal \e[2mfaint\e[0m\n\n"; exec bash --norc
DEMO
printf "title: Server;; workdir: %s;; command: bash --norc\n" "$cfg/home" > "$cfg/tabs.txt"
mkdir -p "$cfg/data/konsole"
if [ "$style" = Skeuopear ]; then for p in "$cfg"/data/konsole/*.profile; do sed -i "/^\[General\]/a Command=bash $cfg/demo.sh" "$p"; done
else printf '[General]\nName=Demo\nParent=FALLBACK/\nCommand=bash %s\n' "$cfg/demo.sh" > "$cfg/data/konsole/Demo.profile"
  printf '[Desktop Entry]\nDefaultProfile=Demo.profile\n' > "$cfg/config/konsolerc"; fi
KONSOLE_ARGS="--hide-toolbars --hide-menubar -p LocalTabTitleFormat=Documents --tabs-from-file $cfg/tabs.txt"
export XDG_DATA_HOME=$cfg/data XDG_CONFIG_HOME=$cfg/config XDG_CACHE_HOME=$cfg/cache VARIANT=$v STYLE=$style APPHOME=$cfg/home KONSOLE_ARGS="$KONSOLE_ARGS"
export QT_PLUGIN_PATH=$PREFIX/lib64/qt6/plugins:$D/prefix/lib64/qt6/plugins
export SKEUOPEAR_FRAME_RECIPES_DIR="$REPO/frame/recipes" SKEUOPEAR_FRAME_RECIPE=skeuopear SOCK=r1e-$$ KWIN_LOG=$out/kwin.log
