#!/bin/bash
# FEAT1 check 14 (runs in the image as root, a throw-away config home): an account with the OLD keys (macdockrc [General]
# edge=right, the user's kwinrc skeuopear_foldEnabled=true) gets them in skeuopearrc through KDE's own kconf_update
# running the image's skeuopear-settings.upd; a 2nd run changes nothing; a fresh account gets nothing written; then
# experiments-sync (dry) and Mac Features itself (offscreen, every section) start.
set -u; fail=0
ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=$((fail+1)); }
KCU=$(ls /usr/libexec/kf6/kconf_update /usr/lib64/libexec/kf6/kconf_update 2>/dev/null | head -1)
[ -x "$KCU" ] && ok "kconf_update at $KCU" || { bad "no kconf_update binary"; exit 1; }
[ -f /usr/share/kconf_update/skeuopear-settings.upd ] && ok "skeuopear-settings.upd installed" || bad "upd missing"
export XDG_CONFIG_HOME=$(mktemp -d) HOME=$(mktemp -d)
printf '[General]\nlaunchers=org.kde.dolphin\nedge=right\n' > "$XDG_CONFIG_HOME/macdockrc"
printf '[Plugins]\nskeuopear_foldEnabled=true\n' > "$XDG_CONFIG_HOME/kwinrc"
"$KCU" --debug /usr/share/kconf_update/skeuopear-settings.upd 2>&1 | tail -5
r() { kreadconfig6 --file "$1" --group "$2" --key "$3"; }
[ "$(r skeuopearrc Dock Position)" = right ] && ok "Dock Position=right from macdockrc edge" || bad "Dock Position: $(r skeuopearrc Dock Position)"
[ "$(r skeuopearrc Experiments FoldClose)" = true ] && ok "FoldClose=true from kwinrc" || bad "FoldClose: $(r skeuopearrc Experiments FoldClose)"
[ "$(r skeuopearrc Experiments SheetDialogs)" = false ] && ok "SheetDialogs=false (image default)" || bad "SheetDialogs: $(r skeuopearrc Experiments SheetDialogs)"
grep -q '^edge=' "$XDG_CONFIG_HOME/macdockrc" && bad "old macdockrc edge still there" || ok "old macdockrc edge removed, launchers kept: $(r macdockrc General launchers)"
cp "$XDG_CONFIG_HOME/skeuopearrc" /tmp/rc1
/usr/libexec/skeuopear/settings-migrate; cmp -s /tmp/rc1 "$XDG_CONFIG_HOME/skeuopearrc" && ok "2nd run changes nothing" || bad "2nd run changed skeuopearrc"
MOTION_SYNC_NO_DBUS=1 /usr/libexec/skeuopear/experiments-sync --dry-run && ok "experiments-sync runs" || bad "experiments-sync"
export XDG_CONFIG_HOME=$(mktemp -d)
/usr/libexec/skeuopear/settings-migrate
[ "$(r skeuopearrc Dock Position)" = left ] && ok "fresh account: Dock left (/etc/xdg)" || bad "fresh Dock: $(r skeuopearrc Dock Position)"
grep -v -e '^\[Migration\]' -e '^Settings=1' -e '^$' "$XDG_CONFIG_HOME/skeuopearrc" && bad "fresh account got keys" || ok "fresh account: only the marker written"
for s in status keyboard scrolling trackpad windows dock experiments; do
  QT_QPA_PLATFORM=offscreen timeout 30 skeuopear-features --section $s --grab /tmp/features-$s.png >/dev/null 2>&1 && [ -s /tmp/features-$s.png ] \
    && ok "Mac Features section $s renders" || bad "Mac Features section $s"
done
[ -f /usr/share/applications/org.skeuopear.features.desktop ] && ok "menu entry org.skeuopear.features.desktop" || bad "no .desktop"
exit $fail
