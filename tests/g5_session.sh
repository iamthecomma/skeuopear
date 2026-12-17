#!/usr/bin/bash
# G5 — real-session check, run INSIDE the test user's real Plasma session on the installed image (not nested, not CI).
#   tests/g5_session.sh [--idle MIN] [--out DIR] [--list]
# 1. RAM start (RSS+swap of KWin, plasmashell, Dock, desktop, Spotlight; MemAvailable) + KWin/plasmashell error count.
# 2. Opens the user's app list (ARCHITECTURE.md "What the user actually uses"; only the ones installed here), waits,
#    screenshots the screen with each app on top (spectacle -b: KWin ScreenShot2, no dialog), leaves them open.
# 3. Desktop switch ×10 there and back (creates a 2nd desktop if there is one only): after each switch the current
#    desktop must be the one asked for within 2 s, else "STUCK".
# 4. Idle --idle minutes (default 60), sampling RAM every 5 min (mem.csv). No input is sent during the idle.
# 5. Desktop switch ×10 again, RAM end, error counts end, crashes (coredumpctl) since start → summary.txt.
# Output: --out (default /var/tmp/g5-$USER-<time>, world-readable so the main account can collect it).
# --list: only print which apps of the list are installed here and exit. Touches nothing outside its output folder
# and the apps it opens; closes nothing (log out to end).
set -u
# UC8 2026-12-17: the 12:37 run slept 12:55-13:38 (Plasma idle-suspend after 15 min) -> hold idle+sleep for the whole run
if [ -z "${G5_INHIBITED:-}" ] && systemd-inhibit --what=idle:sleep --mode=block true 2>/dev/null; then
  exec env G5_INHIBITED=1 systemd-inhibit --what=idle:sleep:handle-lid-switch --who=G5 --why="G5 1 h idle must not suspend" --mode=block bash "$0" "$@"; fi
idle=60; out=/var/tmp/g5-$USER-$(date +%m%d-%H%M); list=0
while [ $# -gt 0 ]; do case $1 in --idle) idle=$2; shift 2;; --out) out=$2; shift 2;; --list) list=1; shift;;
  *) echo "unknown option $1"; exit 2;; esac; done
# desktop ids in order of use (ARCHITECTURE.md l.58-75); own apps by their usual ids; missing ones are skipped
apps="org.kde.konsole org.kde.dolphin com.brave.Browser brave-browser org.kde.systemsettings simplenote
org.keepassxc.KeePassXC org.kde.partitionmanager org.kde.kmines org.mozilla.firefox firefox org.kde.spectacle
org.kde.discover org.kde.kinfocenter org.kde.kwrite org.kde.filelight org.kinotime.KinoTime atelier fanctl-gui
org.kde.ksystemlog"
find_desktop() { local d; for d in ${XDG_DATA_HOME:-$HOME/.local/share} ${XDG_DATA_DIRS:-/usr/local/share:/usr/share}; do
  for x in ${d//:/ }; do [ -f "$x/applications/$1.desktop" ] && { echo "$x/applications/$1.desktop"; return 0; }; done; done
  return 1; }
found=""; for a in $apps; do f=$(find_desktop "$a") && found="$found $f"; done
if [ $list = 1 ]; then for f in $found; do echo "$f"; done; exit 0; fi
[ -n "${WAYLAND_DISPLAY:-}" ] || { echo "run inside the test user's Plasma (Wayland) session"; exit 2; }
mkdir -p "$out" && chmod 755 "$out" || exit 2
exec > >(tee -a "$out/log.txt") 2>&1
t0=$(date '+%Y-%m-%d %H:%M:%S')
echo "G5 start $t0 user=$USER host=$(hostname) image=$(rpm-ostree status --json 2>/dev/null | python3 -c 'import json,sys; d=[x for x in json.load(sys.stdin)["deployments"] if x.get("booted")][0]; print(d.get("container-image-reference") or d.get("origin"))')"
vdm() { gdbus call --session --dest org.kde.KWin --object-path /VirtualDesktopManager "$@" 2>/dev/null; }
vget() { vdm --method org.freedesktop.DBus.Properties.Get org.kde.KWin.VirtualDesktopManager "$1" | grep -oE '[0-9a-f]{8}-[0-9a-f-]{27}'; }
mem() { # label → one csv line: time,label,MemAvailable MB,kwin,plasmashell,dock,desktop,search (RSS+swap MB)
  local line="$(date +%H:%M:%S),$1,$(awk '/MemAvailable/{printf "%d",$2/1024}' /proc/meminfo)" n p kb
  for n in kwin_wayland plasmashell macdock skeuopear-desktop skeuopear-search; do
    kb=0; for p in $({ pgrep -u "$USER" -x "$n"; pgrep -u "$USER" -f "/$n( |$)"; } 2>/dev/null | sort -u); do
      kb=$((kb + $(awk '/^(VmRSS|VmSwap):/{s+=$2} END{print s+0}' /proc/$p/status 2>/dev/null || echo 0))); done
    line="$line,$((kb/1024))"; done
  echo "$line" >> "$out/mem.csv"; echo "mem $line"; }
errs() { journalctl --user --since "$t0" --no-pager 2>/dev/null | grep -ciE 'kwin.*(script|effect).*error|qml.*error|TypeError|ReferenceError|plasmashell.*error'; }
shot() { spectacle -b -n -f -o "$out/$1.png" >/dev/null 2>&1; sleep 1; [ -s "$out/$1.png" ] && echo "shot $1.png" || echo "shot $1 FAILED"; }
switch_test() { # label: 10× to desktop 2 and back, each checked
  local ids cur want i stuck=0
  ids=($(vget desktops))
  if [ ${#ids[@]} -lt 2 ]; then vdm --method org.kde.KWin.VirtualDesktopManager.createDesktop 1 G5 >/dev/null
    sleep 1; ids=($(vget desktops)); fi
  [ ${#ids[@]} -ge 2 ] || { echo "switch $1: cannot read desktops over D-Bus"; return; }
  for i in $(seq 1 20); do want=${ids[$((i % 2))]}
    vdm --method org.freedesktop.DBus.Properties.Set org.kde.KWin.VirtualDesktopManager current "<'$want'>" >/dev/null
    for _ in 1 2 3 4 5 6 7 8 9 10; do sleep 0.2
      cur=$(vget current); [ "$cur" = "$want" ] && break; done
    [ "$cur" = "$want" ] || { stuck=$((stuck+1)); echo "STUCK switch $i: want $want, at $cur"; shot "stuck-$1-$i"; }
  done
  echo "switch $1: 20 switches, $stuck stuck"; echo "$1 $stuck" >> "$out/switch.txt"; }
echo "time,label,avail,kwin,plasmashell,dock,desktop,search" > "$out/mem.csv"
mem start; e0=$(errs); echo "errors at start: $e0"
shot 00-desktop
i=0; for f in $found; do i=$((i+1)); id=$(basename "$f" .desktop)
  echo "open $id"; kioclient exec "$f" >/dev/null 2>&1 & sleep 8; shot "$(printf %02d $i)-$id"; done
mem apps-open
switch_test before-idle
end=$(( $(date +%s) + idle*60 ))
prev=$(date +%s); gaps=0
while [ "$(date +%s)" -lt "$end" ]; do sleep $(( end - $(date +%s) < 300 ? end - $(date +%s) : 300 )); mem idle
  now=$(date +%s); [ $(( now - prev )) -gt 420 ] && { gaps=$((gaps+1)); echo "GAP $(( now - prev )) s before $(date +%T): machine slept, idle INVALID"; }; prev=$now; done
shot 90-after-idle
switch_test after-idle
mem end; e1=$(errs)
crashes=$(coredumpctl list --since "$t0" --no-pager 2>/dev/null | tail -n +2 | grep -c . )
{ echo "G5 $t0 → $(date '+%F %T') idle ${idle} min, apps opened: $i ($(for f in $found; do basename "$f" .desktop; done | tr '\n' ' '))"
  echo "RAM (MB) start/apps-open/end: $(grep -E ',(start|apps-open|end),' "$out/mem.csv" | tr '\n' ' ')"
  echo "desktop switches stuck: $(tr '\n' ' ' < "$out/switch.txt")"
  echo "sleep gaps during idle: ${gaps:-0} (0 = idle valid)"
  echo "journal error lines: start $e0, end $e1 (new $((e1 - e0)))  coredumps since start: $crashes"
  echo "screenshots: $(ls "$out"/*.png 2>/dev/null | wc -l)"; } | tee "$out/summary.txt"
chmod -R a+rX "$out"
