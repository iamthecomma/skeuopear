#!/usr/bin/bash
# G5v — tests/g5_session.sh inside a VIRTUAL Plasma session on the installed image, with no user input at all:
#   kwin_wayland --virtual (software GPU) + private D-Bus + private XDG_RUNTIME_DIR + a NEW-account profile
#   (HOME = fresh copy of /etc/skel, so /etc/xdg new-account defaults and the Skeuopear layout script apply),
#   plasmashell, kded6, and the Skeuopear parts a new account autostarts (systemd user units WantedBy
#   plasma-workspace.target: Dock, desktop icons, Spotlight; started here by hand behind the same
#   `skeuopear-shell active --wait` gate), plus the one-shot new-account helpers.
# NOT covered: DRM/GPU, real seat, SDDM/login, power management (no powerdevil), systemd-managed session units.
#   tests/g5_virtual.sh [--idle MIN] [--out DIR] [--base DIR]
# Run it in its own unit so everything it starts is cleaned up with it (kill = the unit's own cgroup only):
#   systemd-run --user --unit g5v-$(date +%H%M) --collect -p RuntimeMaxSec=100min bash tests/g5_virtual.sh
# Touches only --base (default ~/.cache/G5v, recreated) and --out.
set -u
idle=60; out=/var/tmp/g5-skeuotest-virtual-$(date +%m%d-%H%M); base=$HOME/.cache/G5v; inner=0
while [ $# -gt 0 ]; do case $1 in --idle) idle=$2; shift 2;; --out) out=$2; shift 2;; --base) base=$2; shift 2;;
  --inner) inner=1; shift;; *) echo "unknown option $1"; exit 2;; esac; done
repo=$(cd "$(dirname "$0")/.." && pwd)
if [ $inner = 0 ]; then
  mkdir -p "$out" && chmod 755 "$out" || exit 2
  exec > >(tee -a "$out/g5v.log") 2>&1
  echo "G5v launcher $(date '+%F %T') base=$base out=$out idle=$idle repo=$repo"
  case "$base" in "$HOME"/.cache/*) rm -rf "$base/home" "$base/run";; *) echo "base must be under ~/.cache"; exit 2;; esac
  mkdir -p "$base/run" && chmod 700 "$base/run" && cp -a /etc/skel "$base/home" || exit 2
  unset XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME XDG_STATE_HOME DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS \
        XDG_SESSION_ID XDG_SEAT XDG_VTNR XDG_SESSION_CLASS
  export HOME=$base/home XDG_RUNTIME_DIR=$base/run
  # what /etc/xdg/plasma-workspace/env/env.sh gives a real session
  export XDG_CONFIG_DIRS=/etc/xdg:/usr/share/kde-settings/kde-profile/default/xdg
  export XDG_DATA_DIRS=/usr/share/kde-settings/kde-profile/default/share:/usr/local/share:/usr/share XDG_MENU_PREFIX=kf5-
  export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 XDG_SESSION_TYPE=wayland
  cd "$HOME" || exit 2
  # private-bus artefact: kded6's bluedevil starts obexd, which fails (obex_server_init: the real seat session's obexd
  # already holds the Bluetooth profiles) and is restarted ~200x/s. Mask it on this bus only — Bluetooth is NOT covered.
  # ($XDG_RUNTIME_DIR/dbus-1/services is searched first; dbus takes ~/.local/share from passwd, not $HOME)
  mkdir -p "$XDG_RUNTIME_DIR/dbus-1/services"
  printf '[D-BUS Service]\nName=org.bluez.obex\nExec=/usr/bin/false\n' > "$XDG_RUNTIME_DIR/dbus-1/services/org.bluez.obex.service"
  # idle inhibitor is allowed from ssh/linger (sleep is not: auth_admin_keep for non-local); best effort only
  exec systemd-inhibit --what=idle --who=G5v --why="G5v 1 h idle" --mode=block \
       dbus-run-session -- bash "$0" --inner --idle "$idle" --out "$out" --base "$base"
fi
# ---- inside the private bus ----
J() { local t=$1; shift; systemd-cat -t "$t" "$@"; }   # stdout/err to the user journal under the process's own name
KWIN=$(command -v kwin_wayland)
J kwin_wayland "$KWIN" --virtual --width 1440 --height 900 --socket g5v --no-lockscreen &
for _ in $(seq 1 40); do [ -S "$XDG_RUNTIME_DIR/g5v" ] && break; sleep 0.5; done
[ -S "$XDG_RUNTIME_DIR/g5v" ] || { echo "kwin socket missing"; exit 3; }
export WAYLAND_DISPLAY=g5v QT_QPA_PLATFORM=wayland
dbus-update-activation-environment WAYLAND_DISPLAY QT_QPA_PLATFORM XDG_CURRENT_DESKTOP XDG_SESSION_DESKTOP KDE_FULL_SESSION \
  KDE_SESSION_VERSION XDG_SESSION_TYPE HOME XDG_RUNTIME_DIR XDG_CONFIG_DIRS XDG_DATA_DIRS XDG_MENU_PREFIX 2>/dev/null
echo "kwin up $(date +%T)"
for h in new-user-places gtk4-assets; do [ -x /usr/libexec/skeuopear/$h ] && { J "skeuopear-$h" /usr/libexec/skeuopear/$h; echo "oneshot $h exit $?"; }; done
J kded6 kded6 &
J plasmashell plasmashell &
sleep 3
for p in macdock skeuopear-desktop skeuopear-search; do
  ( if skeuopear-shell active --wait 60; then
      n=0; while :; do J "$p" "/usr/bin/$p"; rc=$?; [ $rc = 0 ] && break; n=$((n+1)); echo "$p exit $rc, restart $n"
        [ $n -ge 10 ] && break; sleep 2; done
    else echo "$p: gate skeuopear-shell active said NO (theme/marker): not started"; fi ) &
done
J skeuopear-keys skeuopear-keys & keys=$!
# parts must be up (RSS > 0) before the run
for _ in $(seq 1 45); do ok=1; for p in plasmashell macdock skeuopear-desktop skeuopear-search; do
  pgrep -u "$USER" -f "(^|/)$p( |$)" >/dev/null || ok=0; done; [ $ok = 1 ] && break; sleep 2; done
echo "parts before G5 ($(date +%T)):"
for p in kwin_wayland kded6 plasmashell macdock skeuopear-desktop skeuopear-search skeuopear-keys; do
  pids=$(pgrep -u "$USER" -f "(^|/)$p( |$)" | tr '\n' ' ')
  rss=0; for q in $pids; do rss=$((rss + $(awk '/^VmRSS:/{print $2}' /proc/$q/status 2>/dev/null || echo 0))); done
  echo "  $p pids=[$pids] RSS=$((rss/1024)) MB"; done
skeuopear-shell status 2>/dev/null | tr -d '\n'; echo
echo "theme=$(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage) marker=$(kreadconfig6 --file skeuopearrc --group Shell --key Layout)"
[ $ok = 1 ] || echo "WARNING: not all parts running before G5 (see above)"
bash "$repo/tests/g5_session.sh" --idle "$idle" --out "$out"; rc=$?
echo "g5_session exit $rc $(date +%T)"
for p in plasmashell macdock skeuopear-desktop skeuopear-search; do
  pgrep -u "$USER" -f "(^|/)$p( |$)" >/dev/null && echo "  end: $p alive" || echo "  end: $p NOT running"; done
journalctl --user --since "-$((idle + 15)) min" --no-pager -t kwin_wayland -t plasmashell -t kded6 -t macdock \
  -t skeuopear-desktop -t skeuopear-search -t skeuopear-keys > "$out/journal-g5v.txt" 2>/dev/null
echo "journal lines of the G5v processes: $(wc -l < "$out/journal-g5v.txt"), error-like: $(grep -ciE 'error|TypeError|ReferenceError|crash|segfault' "$out/journal-g5v.txt")"
chmod -R a+rX "$out"
exit $rc
