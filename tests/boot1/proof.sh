#!/bin/bash
# BOOT2 proof batch: fixed tree (no Skeuopear update scripts + pre-shell-layout before the shell) vs old tree (run2 e7a20fe scripts installed on this host)
cd "$(dirname "$0")"; H=$(cd ../.. && pwd); export READYCHECK=$H/tests/deploy/desktop_ready_check.py
T=$H/image/rootfs/usr/libexec/skeuopear/pre-shell-layout
for n in 1 2 3 4 5 6; do s=$(date +%s); FIXHELPER=$T XSCRIPT=none UPD=1 ./run1.sh pfix$n ok; echo "  ($(( $(date +%s)-s )) s)"; done
for n in 1 2 3; do s=$(date +%s); UPD=1 ./run1.sh pold$n ok; echo "  ($(( $(date +%s)-s )) s)"; done
echo BATCH-DONE
