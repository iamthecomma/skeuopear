#!/bin/bash
# Nested shell check (R2L): a FRESH user's first desktop under the image's defaults. KWin (virtual output) + plasmashell
# start with an empty home; plasmashell builds the layout from the default global theme (Skeuopear's contents/layouts);
# the session units (Dock, desktop icons, Spotlight) are started the way systemd would (their ExecCondition, then
# ExecStart; no systemd user manager in a container); Spotlight is opened over D-Bus; the stock greeter runs in
# --testing mode; Dolphin opens the home folder (R2N: our icons for folders and file types, beside the top bar and Dock).
# Screenshots: desktop.png, spotlight.png, dolphin.png, lock.png. Report: shell-checks.txt, layout.json, logs.
#   run as the test user inside the image:  nested_shell.sh OUTDIR
# Exit 1 = the layout is not ours (not one top panel / a bottom panel / no marker), a unit's gate stayed closed or its
# program died, or plasmashell/KWin logged a script error.
set -u
OUT=${1:?outdir}; mkdir -p "$OUT"
export XDG_RUNTIME_DIR=$(mktemp -d); chmod 700 "$XDG_RUNTIME_DIR"
exec timeout -k 10 300 dbus-run-session -- bash -s "$OUT" <<'INNER'
OUT=$1; SOCK=skeushell-$$; fail=0; W=${SHELL_W:-1280}; H=${SHELL_H:-800}
unset DISPLAY XAUTHORITY
export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 XDG_SESSION_TYPE=wayland
dbus-update-activation-environment WAYLAND_DISPLAY="$SOCK" XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 2>/dev/null
KWIN=/usr/libexec/skeuopear-test/kwin_wayland; [ -x "$KWIN" ] || KWIN=$(command -v kwin_wayland)
export QT_FORCE_STDERR_LOGGING=1 LP_NUM_THREADS=2   # llvmpipe: few render threads (each GL client spawns its own)
note() { echo "$1" | tee -a "$OUT/shell-checks.txt"; }
: > "$OUT/shell-checks.txt"
note "home=$HOME config files before: $(find "$HOME/.config" -type f 2>/dev/null | wc -l)"
# no PAM login in a container: at a real login pam_kwallet creates + opens the wallet, so kded6's accounts module
# (signond) finds it open; here nothing would, and kwalletd's "create a new wallet" wizard covered Dolphin (RVL). The
# test account switches the wallet off in its place (R3F; tests/fresh_user.py checks the image's PAM side).
kwriteconfig6 --file kwalletrc --group Wallet --key Enabled false
note "test account: kwalletrc [Wallet] Enabled=false (stands in for pam_kwallet, which a container has no login for)"
KWIN_EFFECTS_FORCE_ANIMATIONS=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 "$KWIN" --virtual --width "$W" --height "$H" \
  --no-lockscreen --socket "$SOCK" >"$OUT/kwin.log" 2>&1 &
KW=$!
for i in $(seq 60); do gdbus introspect --session --dest org.kde.KWin --object-path /KWin >/dev/null 2>&1 && break; sleep 0.5; done
gdbus introspect --session --dest org.kde.KWin --object-path /KWin >/dev/null 2>&1 || { note "FAIL KWin did not start"; exit 1; }
export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland
plasmashell --no-respawn >"$OUT/plasmashell.log" 2>&1 &
PS=$!
for i in $(seq 120); do
  [ -s "$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc" ] && grep -q "org.kde.panel" "$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc" && break
  sleep 0.5
done
sleep 4   # plasmashell writes its config lazily: let the layout settle
python3 - "$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc" > "$OUT/layout.json" <<'PY'
import configparser, json, sys
cp = configparser.ConfigParser(interpolation=None, strict=False); cp.optionxform = str
cp.read(sys.argv[1])
out = {"panels": [], "desktops": []}
for s in cp.sections():
    p = s.split("][")
    if len(p) == 2 and s.startswith("Containments"):
        c = cp[s]; d = {"id": p[1], "plugin": c.get("plugin"), "location": c.get("location"),
                         "wallpaper": c.get("wallpaperplugin"), "applets": []}
        (out["panels"] if c.get("plugin") == "org.kde.panel" else out["desktops"]).append(d)
for s in cp.sections():
    p = s.split("][")
    if len(p) == 4 and p[2] == "Applets":
        for d in out["panels"] + out["desktops"]:
            if d["id"] == p[1]:
                d["applets"].append(cp[s].get("plugin"))
print(json.dumps(out, indent=1))
PY
python3 - "$OUT/layout.json" <<'PY' | tee -a "$OUT/shell-checks.txt"
import json, sys
L = json.load(open(sys.argv[1]))
locs = [p["location"] for p in L["panels"]]
print(f"layout: panels at locations {locs} (3 = top, 4 = bottom); desktops {[d['plugin'] for d in L['desktops']]}")
print("layout ok" if locs == ["3"] and all(d["plugin"] == "org.kde.desktopcontainment" for d in L["desktops"]) and L["desktops"]
      else "FAIL layout: want one top panel and the plain desktop containment")
bar = [a for p in L["panels"] for a in p["applets"]]
print("top-bar clock: org.skeuopear.clock" if "org.skeuopear.clock" in bar and "org.kde.plasma.digitalclock" not in bar
      else f"FAIL layout: top-bar clock is not ours (CAL1): {bar}")
PY
grep -q "^FAIL layout" "$OUT/shell-checks.txt" && fail=1
m=$(kreadconfig6 --file skeuopearrc --group Shell --key Layout)
note "marker skeuopearrc [Shell] Layout=${m:-<none>}"; [ "$m" = skeuopear ] || fail=1
note "global theme: $(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage) · Meta+Space default: $(kreadconfig6 --file kglobalshortcutsrc --group skeuopear-search --key toggle)"
# a few files so the desktop and Dolphin show folder and file-type icons (empty files: the type comes from the name)
mkdir -p "$HOME"/{Desktop,Documents,Downloads,Music,Pictures,Videos}
for f in Desktop/Notes.txt Desktop/Report.pdf Desktop/Archive.zip Desktop/Photos Notes.txt Report.pdf Photo.png Song.mp3 \
         Movie.mkv Archive.zip Sheet.ods Script.sh Page.html Disk.iso; do
  case $f in Desktop/Photos) mkdir -p "$HOME/$f" ;; *) : > "$HOME/$f" ;; esac
done
# the session units, as systemd would run them
PIDS=()
for u in skeuopear-dock skeuopear-desktop skeuopear-search; do
  f=/usr/lib/systemd/user/$u.service
  cond=$(sed -n 's/^ExecCondition=//p' "$f"); exe=$(sed -n 's/^ExecStart=//p' "$f")
  if $cond; then
    $exe >"$OUT/$u.log" 2>&1 & PIDS+=($!); note "unit $u: gate open, started $exe (pid $!)"
  else
    note "FAIL unit $u: gate closed ($cond)"; fail=1
  fi
done
sleep 8
for p in "${PIDS[@]}"; do kill -0 "$p" 2>/dev/null || { note "FAIL a session program exited early (pid $p; see skeuopear-*.log)"; fail=1; }; done
shot() { timeout 20 spectacle -b -n -f -o "$OUT/$1" >>"$OUT/spectacle.log" 2>&1 && note "screenshot: $1" || note "screenshot: $1 failed (spectacle)"; }
shot desktop.png
r=$(timeout 10 gdbus call --session --dest org.skeuopear.Search --object-path /Search --method org.skeuopear.Search.Toggle 2>&1)
note "Spotlight Toggle over D-Bus: ${r:-ok}"; sleep 3
timeout 10 gdbus call --session --dest org.skeuopear.Search --object-path /Search --method org.skeuopear.Search.Query "Konsole" >/dev/null 2>&1; sleep 3
shot spotlight.png
timeout 10 gdbus call --session --dest org.skeuopear.Search --object-path /Search --method org.skeuopear.Search.Toggle >/dev/null 2>&1; sleep 1
if command -v dolphin >/dev/null; then
  dolphin --new-window "$HOME" >"$OUT/dolphin.log" 2>&1 & DP=$!; sleep 8
  # sidebar places (R3F): KIO has just written the new account's user-places.xbel; run the hook the way
  # skeuopear-new-user-places.path would, then Dolphin reloads the file (KBookmarkManager watches it) before the shot
  X=$HOME/.local/share/user-places.xbel
  if [ -s "$X" ]; then
    cp "$X" "$OUT/user-places-kio.xbel"; /usr/libexec/skeuopear/new-user-places >"$OUT/new-user-places.log" 2>&1; rc=$?
    note "new-user-places: rc=$rc · symbolic places $(grep -c 'icon name="[^"]*-symbolic"' "$X") of $(grep -c '<bookmark ' "$X") bookmarks · marker $([ -e "$HOME/.local/state/skeuopear/new-user-places" ] && echo LEFT || echo gone)"
    cp "$X" "$OUT/user-places.xbel"
    python3 - "$X" /usr/share/skeuopear/sidebar-places.json <<'PY' | tee -a "$OUT/shell-checks.txt"
import json, re, sys
icons = re.findall(r'<bookmark:icon\s+name="([^"]*)"', open(sys.argv[1]).read())
left = sorted({i for i in icons if i in json.load(open(sys.argv[2]))["mapping"]})
print(f"FAIL sidebar places: KIO default icons left {left}" if left else f"sidebar places ok: {icons}")
PY
    sleep 3
  else note "FAIL sidebar places: Dolphin did not write $X"; fi
  shot dolphin.png
  kill "$DP" 2>/dev/null; sleep 1; kill -9 "$DP" 2>/dev/null
  grep -q "^FAIL sidebar places" "$OUT/shell-checks.txt" && fail=1
else note "no dolphin"; fi
GREET=/usr/libexec/kscreenlocker_greet
if [ -x "$GREET" ]; then
  QSG_RENDER_LOOP=basic "$GREET" --testing >"$OUT/greeter.log" 2>&1 & GR=$!; sleep 8; shot lock.png; kill -9 $GR 2>/dev/null
else note "no $GREET"; fi
# script errors: QML/JS errors from plasmashell (layout script, widgets) and KWin scripts/effects
pat='(TypeError|ReferenceError|SyntaxError|is not a function|is not defined|Error during|script error|Script error|qml: .*[Ee]rror|\.qml:[0-9]+:.*[Ee]rror|\.js:[0-9]+)'
grep -E "$pat" "$OUT/plasmashell.log" > "$OUT/plasmashell-errors.txt"
grep -E "$pat" "$OUT/kwin.log" > "$OUT/kwin-errors.txt"
note "plasmashell script errors: $(wc -l < "$OUT/plasmashell-errors.txt") · KWin script errors: $(wc -l < "$OUT/kwin-errors.txt")"
[ -s "$OUT/plasmashell-errors.txt" ] || [ -s "$OUT/kwin-errors.txt" ] && fail=1
kill "${PIDS[@]}" $PS 2>/dev/null; sleep 2; kill -9 "${PIDS[@]}" $PS 2>/dev/null; kill $KW 2>/dev/null; sleep 1; kill -9 $KW 2>/dev/null
note "result: $([ $fail = 0 ] && echo ok || echo FAIL)"
exit $fail
INNER
