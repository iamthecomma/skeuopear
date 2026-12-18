#!/bin/bash
# Check 13 (UPD1/UPD2): on the IMAGE ITSELF, software updates run in a low-priority TOP-LEVEL slice, system side
# (rpm-ostreed, bootc-fetch-apply-updates, flatpak-system-helper) and user side (Discover + its notifier, every account).
# Catches: a slice name with a plain dash (systemd nests "a-b.slice" under "a.slice", where its weights compete with
# nothing: the escaped \x2d keeps it top-level), a drop-in pointing at a missing slice, KDE renaming the Discover desktop
# ids our drop-in directories follow. No systemd runs in the container: files are read, then systemd-analyze verify.
set -u; bad=0
SL='skeuopear\x2dupdates.slice'
for scope in system user; do
  f="/usr/lib/systemd/$scope/$SL"
  [ -f "$f" ] || { echo "MISSING $f"; bad=1; continue; }
  name=${SL%.slice}; case "$name" in *-*) echo "NESTED: $SL has a plain dash"; bad=1;; esac
  echo "== $scope $SL: $(grep -E '^(CPU|IO)Weight=|^MemoryHigh=' "$f" | tr '\n' ' ')"
  grep -q '^CPUWeight=20$' "$f" && grep -qE '^IOWeight=(10|20)$' "$f" || { echo "weights changed"; bad=1; }
  v=--system; [ $scope = user ] && v=--user
  out=$(systemd-analyze verify $v --root=/ "$f" 2>&1); echo "$out" | grep -iF "updates.slice" && { echo "VERIFY complains"; bad=1; }
done
dropin() {  # $1 scope, $2 drop-in dir
  local f="/usr/lib/systemd/$1/$2/50-skeuopear-${3}.conf" s
  [ -f "$f" ] || { echo "MISSING $f"; bad=1; return; }
  s=$(grep -m1 '^Slice=' "$f" | cut -d= -f2)
  [ "$s" = "$SL" ] && echo "ok $1 $2 -> $s" || { echo "BAD $f Slice=$s"; bad=1; }
}
for u in rpm-ostreed.service bootc-fetch-apply-updates.service flatpak-system-helper.service; do dropin system "$u.d" background; done
for d in 'app-org.kde.discover@.service.d' 'app-org.kde.discover-.scope.d' 'app-org.kde.discover.notifier@.service.d' \
         'app-org.kde.discover.notifier-.scope.d'; do dropin user "$d" updates; done
# The drop-in names follow KDE's ids: KIO runs a .desktop app as app-<id>@<uuid>.service (or app-<id>-<n>.scope), the
# xdg-autostart generator as app-<id>@autostart.service.
[ -f /usr/share/applications/org.kde.discover.desktop ] && echo "ok desktop id org.kde.discover" || { echo "Discover desktop id changed"; bad=1; }
[ -f /etc/xdg/autostart/org.kde.discover.notifier.desktop ] && echo "ok autostart id org.kde.discover.notifier" || { echo "notifier autostart id changed"; bad=1; }
# Nothing else may still name the nested slice.
grep -rlE 'Slice=skeuopear-updates\.slice' /usr/lib/systemd /etc/systemd 2>/dev/null && { echo "old nested name still used"; bad=1; }
[ $bad = 0 ] && echo "PASS" || echo "FAIL"; exit $bad
