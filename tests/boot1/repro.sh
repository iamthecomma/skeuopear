#!/bin/bash
# BOOT1 repro: one login of a copy of the user's Plasma config in a private D-Bus + nested KWin (--virtual).
#   repro.sh OUT MODE DELAY
# MODE ok      : kactivitymanagerd starts with a valid current activity (state file holds the real id)
#      stale   : state file holds an unknown id -> kamd starts with CurrentActivity "" ; nothing sets it
#      guard   : stale + SetCurrentActivity DELAY s after kamd is on the bus (what activity-guard did at 12:06:30)
#      fixed   : stale + the image's fix (ExecStartPre helper) run before plasmashell starts
# Order as at 12:06: plasmashell starts first, kamd ~2 s later (shell waits for the activity service).
set -u
OUT=$1; MODE=$2; D=${3:-0.5}
rm -rf "$OUT"; mkdir -p "$OUT"
H=$OUT/home; mkdir -p "$H/.config" "$H/.local/state" "$H/.local/share" "$H/.cache" "$H/Desktop"
for f in kdeglobals plasmashellrc plasma-org.kde.plasma.desktop-appletsrc kactivitymanagerdrc skeuopearrc kwinrc plasma-localerc; do
  cp ~/.config/$f "$H/.config/" 2>/dev/null
done
cp -r ~/.local/share/plasma "$H/.local/share/" 2>/dev/null
if [ -n "${UPD:-}" ]; then   # state before 12:06: stock clock in the bar, the two skeuopear update scripts not yet run
  [ "$UPD" = battery ] || [ "$UPD" = keep ] || sed -i 's/^\[Containments\]\[41\]\[Applets\]\[64\]$/[Containments][41][Applets][45]/; s/^plugin=org.skeuopear.clock$/plugin=org.kde.plasma.digitalclock/; s/^AppletOrder=42;43;44;46;64;63$/AppletOrder=42;43;44;46;45;63/' "$H/.config/plasma-org.kde.plasma.desktop-appletsrc"
  if [ -n "${XSCRIPT:-}" ]; then   # a SYSTEM data dir (Plasma skips update scripts under XDG_DATA_HOME): full symlink copy of the shell package + the script
    SD=$OUT/sysdata/plasma/shells; mkdir -p "$SD"; cp -rs /usr/share/plasma/shells/org.kde.plasma.desktop "$SD/"
    rm -f "$SD/org.kde.plasma.desktop/contents/updates/"*.js
    [ "$XSCRIPT" = none ] || cp "$XSCRIPT" "$SD/org.kde.plasma.desktop/contents/updates/"   # none = the fixed image: no Skeuopear update scripts
    export XDG_DATA_DIRS=$OUT/sysdata:/usr/local/share:/usr/share
  fi
  [ "$UPD" = clock ] || [ "$UPD" = custom ] || [ "$UPD" = keep ] || sed -i 's#,/usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/skeuopear-battery-b-undo.js##' "$H/.config/plasmashellrc"
  [ "$UPD" = battery ] || [ "$UPD" = custom ] || [ "$UPD" = keep ] || sed -i 's#,/usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/skeuopear-clock-calendar.js##' "$H/.config/plasmashellrc"
fi
[ -n "${RENUM:-}" ] && sed -i 's/^\[Containments\]\[41\]\[Applets\]\[46\]\[Applets\]\[64\]/[Containments][41][Applets][46][Applets][67]/' "$H/.config/plasma-org.kde.plasma.desktop-appletsrc"
ACT=$(sed -n 's/^\([0-9a-f-]\{36\}\)=.*/\1/p' "$H/.config/kactivitymanagerdrc" | head -1)
case $MODE in ok) CUR=$ACT ;; *) CUR=00000000-dead-beef-0000-000000000000 ;; esac
printf '[main]\ncurrentActivity=%s\n' "$CUR" > "$H/.local/state/kactivitymanagerdstaterc"
sed -i '/^\[main\]/,/^$/d' "$H/.config/kactivitymanagerdrc"
for f in Notes.txt Report.pdf Archive.zip; do : > "$H/Desktop/$f"; done; mkdir -p "$H/Desktop/Photos"
export HOME=$H XDG_CONFIG_HOME=$H/.config XDG_STATE_HOME=$H/.local/state XDG_DATA_HOME=$H/.local/share XDG_CACHE_HOME=$H/.cache
export XDG_RUNTIME_DIR=$OUT/run; mkdir -m 700 -p "$XDG_RUNTIME_DIR"
exec timeout -k 5 120 dbus-run-session -- bash -s "$OUT" "$MODE" "$D" "$ACT" <<'INNER'
OUT=$1; MODE=$2; D=$3; ACT=$4; SOCK=boot1-$$
unset DISPLAY XAUTHORITY
export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 XDG_SESSION_TYPE=wayland
export QT_FORCE_STDERR_LOGGING=1 LP_NUM_THREADS=2 QT_LOGGING_RULES="kwin_scripting.debug=true;js.debug=true"
dbus-update-activation-environment WAYLAND_DISPLAY="$SOCK" XDG_CURRENT_DESKTOP=KDE KDE_FULL_SESSION=true 2>/dev/null
ts() { date +%T.%N | cut -c1-12; }
KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1463 --height 914 --no-lockscreen --socket "$SOCK" >"$OUT/kwin.log" 2>&1 &
for i in $(seq 60); do gdbus introspect --session --dest org.kde.KWin --object-path /KWin >/dev/null 2>&1 && break; sleep 0.3; done
export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland
/usr/libexec/at-spi-bus-launcher --launch-immediately >"$OUT/atspi.log" 2>&1 &   # private bus: activation of org.a11y.Bus is refused
for i in $(seq 50); do gdbus call --session --dest org.a11y.Bus --object-path /org/a11y/bus --method org.a11y.Bus.GetAddress >/dev/null 2>&1 && break; sleep 0.1; done
/usr/libexec/at-spi2-registryd --use-gnome-session=false >>"$OUT/atspi.log" 2>&1 &   # its systemd activation would reach the real user manager
ACTBUS="--dest org.kde.ActivityManager --object-path /ActivityManager/Activities --method org.kde.ActivityManager.Activities"
if [ -n "${FIXHELPER:-}" ]; then   # the fix: what ExecStartPre runs, before plasmashell
  echo "$(ts) ExecStartPre: $FIXHELPER" >> "$OUT/events.txt"; $FIXHELPER >>"$OUT/events.txt" 2>&1
fi
echo "$(ts) plasmashell start" >> "$OUT/events.txt"
QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1 plasmashell --no-respawn >"$OUT/plasmashell.log" 2>&1 &
if true; then
  sleep 2
  echo "$(ts) kamd start" >> "$OUT/events.txt"
  /usr/libexec/kactivitymanagerd >"$OUT/kamd.log" 2>&1 &
  for i in $(seq 100); do gdbus call --session $ACTBUS.CurrentActivity >/dev/null 2>&1 && break; sleep 0.05; done
  echo "$(ts) kamd on bus; current=$(gdbus call --session $ACTBUS.CurrentActivity)" >> "$OUT/events.txt"
fi
if [ "$MODE" = guard ]; then
  sleep "$D"; gdbus call --session $ACTBUS.SetCurrentActivity "$ACT" >/dev/null
  echo "$(ts) guard: SetCurrentActivity $ACT" >> "$OUT/events.txt"
fi
sleep 14
cat > "$OUT/list.js" <<'JS'
var ws = workspace.windowList ? workspace.windowList() : workspace.clientList();
for (var i = 0; i < ws.length; i++) { var w = ws[i]; var g = w.frameGeometry;
  print("BOOT1WIN " + w.resourceClass + " dock=" + w.dock + " desktopWindow=" + w.desktopWindow + " geo=" + g.x + "," + g.y + "," + g.width + "x" + g.height + " caption=" + w.caption); }
JS
id=$(gdbus call --session --dest org.kde.KWin --object-path /Scripting --method org.kde.kwin.Scripting.loadScript "$OUT/list.js" boot1list | grep -o '[0-9]\+' | head -1)
gdbus call --session --dest org.kde.KWin --object-path /Scripting/Script$id --method org.kde.kwin.Script.run >/dev/null 2>&1
sleep 1
grep -o 'BOOT1WIN.*' "$OUT/kwin.log" | sed 's/^BOOT1WIN //' > "$OUT/windows.txt"
gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell --method org.kde.PlasmaShell.evaluateScript \
 'var s=""; panels().forEach(function(p){s+="panel "+p.id+" screen="+p.screen+" loc="+p.location+" ; "}); desktops().forEach(function(d){s+="desktop "+d.id+" "+d.type+" screen="+d.screen+" ; "}); print(s)' > "$OUT/shell-js.txt" 2>&1
echo "$(ts) current at end=$(gdbus call --session $ACTBUS.CurrentActivity)" >> "$OUT/events.txt"
timeout 20 spectacle -b -n -f -o "$OUT/desktop.png" >"$OUT/spectacle.log" 2>&1
# BOOT2: the image's own check (tests/deploy/desktop_ready_check.py) must fail on the bug and pass on the fix
[ -n "${READYCHECK:-}" ] && timeout 60 python3 -I "$READYCHECK" --json > "$OUT/ready.json" 2>"$OUT/ready.err"; echo "ready_rc=$?" >> "$OUT/events.txt"
kill $(jobs -p) 2>/dev/null
if grep -q "^plasmashell dock=true" "$OUT/windows.txt"; then echo "panel=yes" ; else echo "panel=NO"; fi > "$OUT/result.txt"
INNER
