# The hand-over (D4): the nested shell starts with the Plasma Dock panel (KEEP_PLASMA_DOCK=1); handover.py enter
# records it, carries launchers + Launchpad over, removes it and starts macdock; leave stops macdock and rebuilds it.
export MACDOCK_BIN="$GRANT/bin/macdock" XDG_STATE_HOME="$OUT/state"
H="$(dirname "$STEPS_REAL")/../../handover.py"
pause 4
shot 01-plasma-dock
python3 "$H" status > "$OUT/status-1.json" 2>>"$OUT/handover.log"
python3 "$H" enter 2>>"$OUT/handover.log"
pause 5
shot 02-macdock
# Meta+F4 is the Dock's now (the widget that held it went with the panel)
ptr key super+f4
pause 1.5
shot 02b-meta-f4
ptr key esc
pause 1
python3 "$H" status > "$OUT/status-2.json" 2>>"$OUT/handover.log"
cp "$XDG_CONFIG_HOME/macdockrc" "$OUT/macdockrc.after-enter" 2>/dev/null
python3 "$H" leave 2>>"$OUT/handover.log"
pause 4
shot 03-plasma-dock-back
python3 "$H" status > "$OUT/status-3.json" 2>>"$OUT/handover.log"
cp "$XDG_STATE_HOME/macdock/"*.json "$OUT/" 2>/dev/null
# and in again (the second entry: record replaced, nothing imported twice)
python3 "$H" enter 2>>"$OUT/handover.log"
pause 4
shot 04-macdock-again
python3 "$H" status > "$OUT/status-4.json" 2>>"$OUT/handover.log"
python3 "$H" leave 2>>"$OUT/handover.log"
pause 3
