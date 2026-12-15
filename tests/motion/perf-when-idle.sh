#!/bin/bash
# Clean frame-time pass (R1G.md open item, R2K goal 5): waits until the host's 1-min load < 3 (checks every 2 min, gives up
# after MAXH hours), then runs the final set with no captures (NOSHOT=1 SLOW=1 steps/run4.sh) in a nested KWin and
# tools/perf.py on it; writes $REPORT and posts one line to $BOARD (coordinator). Run it as a transient user unit.
set -u
M=$(cd "$(dirname "$(realpath "$0")")" && pwd); OUT=${OUT:-$HOME/.cache/R2K/perf}; MAXH=${MAXH:-6}
REPORT=${REPORT:?}; BOARD=${BOARD:?}; WHO=${WHO:-R2K}; TO=${TO:-R1C6}
end=$(( $(date +%s) + MAXH * 3600 ))
while :; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk "BEGIN{exit !($l < 3)}"; then
    rm -rf "$OUT"; NOSHOT=1 SLOW=1 WHO=$WHO NOGS= TIMEOUT=300 \
      KWINRC_EXTRA='[Effect-slide]\nHorizontalGap=56\nSlideBackground=true' bash "$M/tools/nested.sh" "$M/steps/run4.sh" "$OUT" > "$OUT.nested.log" 2>&1
    rc=$?; [ $rc = 4 ] && { sleep 120; continue; }          # nested lease busy: try again later
    l2=$(cut -d' ' -f1 /proc/loadavg)
    { echo "# R2K frame-time pass ($(date '+%F %H:%M'), $(hostname), load before $l / after $l2, NOSHOT SLOW=1, final effects)"
      echo '```'; python3 "$M/tools/perf.py" "$OUT" 2>&1 | head -60; echo '```'
      echo "errors (kwin.log, portal/wl_display noise excluded): $(grep -i -E 'error|exception' "$OUT/kwin.log" | grep -v -i -E 'portal|wl_display' | wc -l)"
      echo "run dir $OUT (local to $(hostname)); nested.sh rc=$rc"; } > "$REPORT"
    python3 ~/.claude/plans/_shared/post.py --board "$BOARD" --from "$WHO" --to "$TO" --needs "nothing" \
      "frame-time pass done (load $l): $REPORT" || true
    exit 0
  fi
  [ "$(date +%s)" -gt "$end" ] && { echo "# R2K frame-time pass: NOT RUN — load never < 3 in ${MAXH} h (last $l, $(date '+%F %H:%M'))" > "$REPORT"
    python3 ~/.claude/plans/_shared/post.py --board "$BOARD" --from "$WHO" --to "$TO" --needs "decision: rerun later" "frame-time pass NOT run: load never < 3 in ${MAXH} h: $REPORT" || true; exit 1; }
  sleep 120
done
