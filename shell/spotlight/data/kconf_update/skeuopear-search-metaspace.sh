#!/bin/sh
# kconf_update script (skeuopear-search-metaspace.upd), run once per account by kded6 at the next login after the image
# update. In kglobalshortcutsrc [services][org.kde.krunner.desktop] it drops "Meta+Space" from the tab-separated _launch
# list (stored with a literal "\t"); nothing else in the file changes. kglobalaccel (inside KWin) keeps shortcuts in
# memory and writes them back, so the running daemon is told too: KRunner's live keys minus Meta+Space via
# setForeignShortcutKeys, then skeuopear-search re-registers ⌘Space (try-restart). Never fails the login.
cfg="${XDG_CONFIG_HOME:-$HOME/.config}/kglobalshortcutsrc"
META_SPACE=268435488            # Qt::META | Qt::Key_Space
if [ -f "$cfg" ]; then
    tmp="$cfg.skeuopear-search.$$"
    changed=$(awk -v out="$tmp" '
        /^[ \t]*\[/ { grp = $0; gsub(/^[ \t]+|[ \t]+$/, "", grp) }
        {
            if (grp == "[services][org.kde.krunner.desktop]" && $0 ~ /^_launch=/) {
                v = substr($0, 9); n = split(v, k, /\\t/); s = ""; hit = 0
                for (i = 1; i <= n; i++) { if (k[i] == "Meta+Space") { hit = 1; continue }; s = (s == "" ? k[i] : s "\\t" k[i]) }
                if (hit) { print "yes"; if (s == "") s = "none"; print "_launch=" s > out; next }
            }
            print $0 > out
        }' "$cfg") || { rm -f "$tmp"; changed=""; }
    if [ -n "$changed" ]; then
        cp -p "$cfg" "$cfg.bak-skeuopear-search" 2>/dev/null
        cat "$tmp" > "$cfg"     # same inode and mode as before
    fi
    rm -f "$tmp"
fi
# the live daemon (absent outside a session: then the file is all there is)
live=$(gdbus call --session -d org.kde.kglobalaccel -o /kglobalaccel -m org.kde.KGlobalAccel.shortcut \
       "['org.kde.krunner.desktop','_launch','','']" 2>/dev/null) || exit 0
case "$live" in *"$META_SPACE"*) ;; *) exit 0;; esac
keys=$(printf '%s' "$live" | tr -d '()[],' | tr ' ' '\n' | grep -E '^[0-9]+$' | grep -vx "$META_SPACE" | paste -sd, -)
gdbus call --session -d org.kde.kglobalaccel -o /kglobalaccel -m org.kde.KGlobalAccel.setForeignShortcut \
    "['org.kde.krunner.desktop','_launch','KRunner','KRunner']" "@ai [${keys}]" >/dev/null 2>&1
systemctl --user try-restart skeuopear-search.service >/dev/null 2>&1
exit 0
