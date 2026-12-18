#!/bin/bash
# UPD1: measure what an image stage does to the desktop. Usage: tests/updates/stage_probe.sh <out-dir> [<image ref>]
# 60 s idle baseline, then stages <image ref> (default: re-stage the pending one: cleanup -p + rebase to the same ref) while
# probe.py (in an app.slice scope, like a user app) logs 4 KB fdatasync latency, 50 ms sleep jitter and PSI; records which
# cgroup rpm-ostreed ran in (expect /skeuopear\x2dupdates.slice/rpm-ostreed.service on an image with UPD1) and kwin journal lines.
# Never reboots. polkit lets a local wheel user run cleanup/rebase without a password.
set -u; O=${1:?out dir}; mkdir -p "$O"; H=$(dirname "$(readlink -f "$0")")
IMG=${2:-$(rpm-ostree status --json | python3 -c "import json,sys;d=[x for x in json.load(sys.stdin)['deployments'] if x.get('staged')];print(d[0]['container-image-reference'] if d else '')")}
[ -n "$IMG" ] || { echo "nothing staged: pass an image ref"; exit 2; }
systemd-run --user --scope --quiet python3 "$H/probe.py" "$O/baseline.tsv" 60
date -Is > "$O/stage.start"
systemd-run --user --scope --quiet python3 "$H/probe.py" "$O/stage.tsv" 3600 & P=$!
( while kill -0 $P 2>/dev/null; do p=$(systemctl show -p MainPID --value rpm-ostreed); [ "$p" != 0 ] && echo "$(date +%s) $(cat /proc/$p/cgroup 2>/dev/null)"; sleep 5; done ) > "$O/cgroup.log" &
[ -z "${2:-}" ] && { rpm-ostree cleanup -p > "$O/rpm-ostree.log" 2>&1; echo "cleanup rc=$?" >> "$O/rpm-ostree.log"; }
rpm-ostree rebase "$IMG" >> "$O/rpm-ostree.log" 2>&1; echo "rebase rc=$?" >> "$O/rpm-ostree.log"
date -Is > "$O/stage.end"; sleep 30; kill $P
journalctl -b --since "$(cat "$O/stage.start")" --no-pager -o short-iso | grep -E 'kwin_wayland|Created deployment' > "$O/journal.log"
python3 "$H/stats.py" "$O/baseline.tsv" "$O/stage.tsv" | tee "$O/summary.txt"
echo "kwin EBUSY: $(grep -c EBUSY "$O/journal.log")  rpm-ostreed cgroup: $(awk '{print $2}' "$O/cgroup.log" | sort -u | tr '\n' ' ')" | tee -a "$O/summary.txt"
