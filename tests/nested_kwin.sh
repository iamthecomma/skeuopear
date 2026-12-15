#!/bin/bash
# Nested KWin check: KWin (virtual backend, no screen) starts under the image's defaults as a fresh user; the window
# decoration it loads and every Skeuopear KWin effect/script shipped in /usr/share/kwin are reported; a test window is
# opened and the whole output is screenshotted for review (not compared yet).
#   run as the test user inside the image:  nested_kwin.sh OUTDIR
# Exit 1 = KWin did not start, a shipped Skeuopear effect/script did not load, or the decoration is not the image's
# default (/etc/xdg/kwinrc library=).
set -u
OUT=${1:?outdir}; mkdir -p "$OUT"
export XDG_RUNTIME_DIR=$(mktemp -d); chmod 700 "$XDG_RUNTIME_DIR"
exec dbus-run-session -- bash -s "$OUT" <<'INNER'
OUT=$1; SOCK=skeutest-$$; fail=0
unset DISPLAY XAUTHORITY
# spectacle picks KWin's own screenshot interface only in a KDE session; on-demand D-Bus services draw on the nested KWin
export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true
dbus-update-activation-environment WAYLAND_DISPLAY="$SOCK" XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true 2>/dev/null
KWIN=/usr/libexec/skeuopear-test/kwin_wayland; [ -x "$KWIN" ] || KWIN=$(command -v kwin_wayland)
export QT_FORCE_STDERR_LOGGING=1
{ echo "uid=$(id -u) runtime=$XDG_RUNTIME_DIR dri=$(ls /dev/dri 2>&1 | tr '\n' ' ')"; } > "$OUT/kwin-env.txt"
# llvmpipe = software renderer: KWin then reports animations unsupported and refuses every animated effect
# (stock slide too); force them, the check is whether OUR effects load, not how fast they draw
KWIN_EFFECTS_FORCE_ANIMATIONS=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 QT_LOGGING_RULES="kwin_*.debug=true" "$KWIN" --virtual --width 1280 --height 800 --no-lockscreen --socket "$SOCK" >"$OUT/kwin.log" 2>&1 &
KW=$!
for i in $(seq 60); do
  gdbus introspect --session --dest org.kde.KWin --object-path /KWin >/dev/null 2>&1 && break; sleep 0.5
done
if ! gdbus introspect --session --dest org.kde.KWin --object-path /KWin >/dev/null 2>&1; then
  echo "KWin did not start (see kwin.log)"; kill $KW 2>/dev/null; exit 1
fi
gdbus call --session --dest org.kde.KWin --object-path /KWin --method org.kde.KWin.supportInformation \
  | sed -e "s/^('//" -e "s/',)$//" -e 's/\\n/\n/g' > "$OUT/support.txt"
grep -i -A3 "^Decoration" "$OUT/support.txt" | head -8 > "$OUT/decoration.txt"
for d in /usr/share/kwin/effects/skeuopear* /usr/share/kwin/builtin-effects/skeuopear*; do
  [ -e "$d" ] || continue; id=$(basename "$d")
  r=$(gdbus call --session --dest org.kde.KWin --object-path /Effects --method org.kde.kwin.Effects.loadEffect "$id")
  r2=$(gdbus call --session --dest org.kde.KWin --object-path /Effects --method org.kde.kwin.Effects.isEffectLoaded "$id")
  echo "effect $id: $r2" | tee -a "$OUT/kwin-checks.txt"; [[ $r2 == *true* ]] || fail=1
done
# effects the image switches on in /etc/xdg/kwinrc should be loaded at start (reported; the explicit load above decides)
for id in $(sed -n 's/^\(skeuopear-[a-z0-9-]*\)Enabled=true$/\1/p' /etc/xdg/kwinrc 2>/dev/null); do
  grep -qx "$id" "$OUT/support.txt" && echo "default-on $id: loaded at start" || echo "default-on $id: NOT in Loaded Effects at start"
done | tee -a "$OUT/kwin-checks.txt"
# scripts: enabled ones are loaded by KWin; others (the tiler ships off) are loaded here to prove they load
for d in /usr/share/kwin/scripts/skeuopear*; do
  [ -e "$d" ] || continue; id=$(basename "$d")
  r=$(gdbus call --session --dest org.kde.KWin --object-path /Scripting --method org.kde.kwin.Scripting.isScriptLoaded "$id")
  how=enabled
  if [[ $r != *true* ]]; then
    # switched on the way a user does (Plugins key + reconfigure), in this throwaway test account
    how=switched-on-by-test
    kwriteconfig6 --file kwinrc --group Plugins --key "${id}Enabled" true
    gdbus call --session --dest org.kde.KWin --object-path /KWin --method org.kde.KWin.reconfigure >/dev/null; sleep 2
    r=$(gdbus call --session --dest org.kde.KWin --object-path /Scripting --method org.kde.kwin.Scripting.isScriptLoaded "$id")
  fi
  echo "script $id ($how): $r" | tee -a "$OUT/kwin-checks.txt"; [[ $r == *true* ]] || fail=1
done
echo "decoration: $(tr '\n' ' ' < "$OUT/decoration.txt")" | tee -a "$OUT/kwin-checks.txt"
want=$(sed -n 's/^library=//p' /etc/xdg/kwinrc 2>/dev/null | head -1)
# no library= in /etc/xdg/kwinrc = KWin falls back to Breeze: that is a failure of the image, not a skip
if [ -z "$want" ]; then echo "decoration: /etc/xdg/kwinrc has no library= (image default missing)" | tee -a "$OUT/kwin-checks.txt"; fail=1
elif ! grep -q "Plugin: $want" "$OUT/decoration.txt"; then
  echo "decoration: image default $want NOT loaded" | tee -a "$OUT/kwin-checks.txt"; fail=1; fi
grep -i "skeuopear\|kdecoration\|js:\|qml:" "$OUT/kwin.log" | grep -i "error\|fail\|refus\|cannot\|warning" | head -20 > "$OUT/kwin-errors.txt"
echo "kwin.log lines mentioning our parts with error/warning: $(wc -l < "$OUT/kwin-errors.txt") (kwin-errors.txt)" | tee -a "$OUT/kwin-checks.txt"
# a test window + screenshot (for review)
WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland python3 -c '
import sys; from PySide6 import QtWidgets as W, QtCore
a=W.QApplication(sys.argv); w=W.QMainWindow(); w.setWindowTitle("Skeuopear test window")
c=W.QWidget(); l=W.QVBoxLayout(c); l.addWidget(W.QLabel("Nested KWin check")); l.addWidget(W.QPushButton("Button"))
w.setCentralWidget(c); w.resize(480,300); w.move(100,100); w.show(); QtCore.QTimer.singleShot(8000,a.quit); a.exec()' &
APP=$!; sleep 4
if command -v spectacle >/dev/null; then
  WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland timeout 20 spectacle -b -n -f -o "$OUT/kwin.png" >/dev/null 2>&1 \
    && echo "screenshot: kwin.png" || echo "screenshot: spectacle failed (not a failure of the check)"
fi
wait $APP 2>/dev/null; kill $KW 2>/dev/null; wait $KW 2>/dev/null
exit $fail
INNER
