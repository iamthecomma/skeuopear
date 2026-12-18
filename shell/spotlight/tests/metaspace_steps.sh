#!/bin/bash
# FILES1: STEPS for tests/motion/tools/nested.sh (NESTED KWin only, own bus + HOME; global shortcuts ON via NOGS=).
# Reproduces his conflict (KRunner's stored _launch also holds Meta+Space), presses ⌘Space (evdev Meta+Space) with fake
# input, runs the kconf_update skeuopear-search-metaspace.sh, presses again. Verdict lines "RESULT ..." in $OUT/result.txt.
#   NOGS= WHO=FILES1 tests/motion/tools/nested.sh shell/spotlight/tests/metaspace_steps.sh OUTDIR
H="$(dirname "$(realpath "$0")")"; REPO="$H/../../.."; I="python3 $REPO/tests/tiler/input.py"
R="$OUT/result.txt"; : > "$R"
MS=268435488
# systemctl --user would reach the REAL user manager (it is not on our bus): stub it for the migration script
mkdir -p "$OUT/bin"; printf '#!/bin/sh\necho "systemctl $*" >> "%s/systemctl.log"\n' "$OUT" > "$OUT/bin/systemctl"; chmod +x "$OUT/bin/systemctl"
g() { gdbus call --session -d org.kde.kglobalaccel -o /kglobalaccel -m "org.kde.KGlobalAccel.$@"; }
holders() { g getGlobalShortcutsByKey $MS | grep -o "'[a-z.-]*desktop'\|'skeuopear-search'" | sort -u | tr '\n' ' '; }
wins() { $KW js 'print("WINS " + workspace.windowList().filter(w => w.normalWindow || w.dialog || w.specialWindow).map(w => w.resourceClass).join(","))' >/dev/null; sleep 0.5; grep "WINS " "$OUT/kwin.log" | tail -1 | sed 's/.*WINS //'; }
# 1. the conflict as it is in his file: KRunner service launch = Search, Alt+Space, Alt+F2, Meta+Space
g doRegister "['org.kde.krunner.desktop','_launch','KRunner','KRunner']" >/dev/null
g setShortcut "['org.kde.krunner.desktop','_launch','KRunner','KRunner']" "@ai [150994993,134217760,16777362,$MS]" 6 >/dev/null
skeuopear-search > "$OUT/search.log" 2>&1 &
for i in $(seq 40); do gdbus introspect --session -d org.skeuopear.Search -o /Search >/dev/null 2>&1 && break; sleep 0.25; done
sleep 1
echo "before: holders of Meta+Space = $(holders)" >> "$R"
grep -A1 "krunner" "$HOME/.config/kglobalshortcutsrc" >> "$R"
$I key 125 57; sleep 2
$KW shot "$OUT/1-before.png"; echo "before: windows after ⌘Space = $(wins)" >> "$R"
$I key 1; sleep 0.5   # Escape closes whatever ⌘Space opened (no kill: S2)
# 2. the per-account migration, exactly as kded6 runs it
PATH="$OUT/bin:$PATH" sh "$REPO/shell/spotlight/data/kconf_update/skeuopear-search-metaspace.sh"; echo "migration rc=$?" >> "$R"
sleep 1
echo "after: holders of Meta+Space = $(holders)" >> "$R"
echo "after: krunner live keys = $(g shortcut "['org.kde.krunner.desktop','_launch','','']")" >> "$R"
echo "after: file krunner lines: $(grep -A1 'krunner' "$HOME/.config/kglobalshortcutsrc" | tr '\n' ' ')" >> "$R"
$I key 125 57; sleep 2
$KW shot "$OUT/2-after.png"; echo "after: windows after ⌘Space = $(wins)" >> "$R"
$I key 125 57; sleep 1.5
$KW shot "$OUT/3-toggle-off.png"; echo "after: windows after 2nd ⌘Space = $(wins)" >> "$R"
cat "$OUT/systemctl.log" >> "$R" 2>/dev/null
