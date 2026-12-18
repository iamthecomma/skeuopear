#!/bin/sh
# kconf_update script (skeuopear-motion-rivals.upd), run once per account by kded6 at the next login after the image
# update. In kwinrc [Plugins] it deletes:
#   - "<rival>Enabled=true" for the stock effects in the same System Settings exclusive group as one of our picks
#     (magiclamp/squash = minimize, maximize, fullscreen, fade/glide = open/close, fadedesktop = desktop switch) and the
#     old fedora-mac-desktop effects (mac-genie, mac-glide: the stretching one, user 2026-12-12);
#   - "<x>Enabled[$d]" for those and for our picks: kwriteconfig6 --delete writes that marker, which hides /etc/xdg and
#     falls back to the plugin's built-in default (magiclamp, squash, maximize ... on).
# Lines are deleted, never written: the account then reads /etc/xdg/kwinrc (Skeuopear's picks). A user who later picks a
# rival in System Settings keeps it (this runs once). Then KWin is told: the removed rivals are unloaded, reconfigure
# loads ours. Never fails the login: every error is ignored.
RIVALS="magiclamp squash maximize fullscreen fade glide fadedesktop mac-genie mac-glide"
OURS="skeuopear_genie skeuopear_zoom skeuopear_maximise skeuopear_spaces skeuopear_missioncontrol scale slide"
cfg="${XDG_CONFIG_HOME:-$HOME/.config}/kwinrc"
[ -f "$cfg" ] || exit 0
tmp="$cfg.skeuopear-motion.$$"
removed=$(awk -v rivals="$RIVALS" -v ours="$OURS" -v out="$tmp" '
    BEGIN { n = split(rivals, r, " "); for (i = 1; i <= n; i++) riv[r[i]] = 1
            n = split(ours, o, " "); for (i = 1; i <= n; i++) our[o[i]] = 1 }
    /^[ \t]*\[/ { grp = $0; gsub(/^[ \t]+|[ \t]+$/, "", grp) }
    {
        drop = 0
        if (grp == "[Plugins]" && match($0, /^[ \t]*[A-Za-z0-9_.-]+Enabled(\[\$d\])?[ \t]*=?/)) {
            line = $0; gsub(/[ \t]/, "", line)
            key = line; sub(/=.*/, "", key)
            marker = (key ~ /\[\$d\]$/); sub(/\[\$d\]$/, "", key); sub(/Enabled$/, "", key)
            val = line; if (!sub(/^[^=]*=/, "", val)) val = ""
            if (marker && ((key in riv) || (key in our))) drop = 1
            if (!marker && (key in riv) && tolower(val) == "true") drop = 1
        }
        if (drop) { print key } else { print $0 > out }
    }' "$cfg") || { rm -f "$tmp"; exit 0; }
if [ -z "$removed" ]; then rm -f "$tmp"; exit 0; fi
[ -f "$tmp" ] || : > "$tmp"
cp -p "$cfg" "$cfg.bak-skeuopear-motion" 2>/dev/null
cat "$tmp" > "$cfg" && rm -f "$tmp"     # same inode and mode as before
q=$(command -v qdbus6 || command -v qdbus-qt6 || true)
for e in $removed; do
    case " $RIVALS " in *" $e "*)
        if [ -n "$q" ]; then "$q" org.kde.KWin /Effects org.kde.kwin.Effects.unloadEffect "$e" >/dev/null 2>&1
        else gdbus call --session -d org.kde.KWin -o /Effects -m org.kde.kwin.Effects.unloadEffect "$e" >/dev/null 2>&1; fi;;
    esac
done
if [ -n "$q" ]; then "$q" org.kde.KWin /KWin reconfigure >/dev/null 2>&1
else gdbus call --session -d org.kde.KWin -o /KWin -m org.kde.KWin.reconfigure >/dev/null 2>&1; fi
exit 0
