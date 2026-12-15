# R1I item 4: what Dolphin exposes on D-Bus for a hook-free hand-over (nested, demo files only)
for i in 1 2 3; do echo demo > "$APPHOME/Downloads/file$i.txt"; done
dolphin --new-window "$APPHOME/Downloads" >"$OUT/dolphin.log" 2>&1 & DPID=$!; NPIDS="$NPIDS $DPID"; sleep 6
svc=$(python3 "$HERE/db.py" | grep -o "org.kde.dolphin-[0-9]*" | head -1); echo "service: $svc" > "$OUT/dbus.txt"
python3 "$HERE/db.py" "$svc" >> "$OUT/dbus.txt" 2>&1
win=$(python3 "$HERE/db.py" "$svc" | grep -E "^/dolphin/Dolphin_[0-9]+$" | head -1); echo "window object: $win" >> "$OUT/dbus.txt"
python3 "$HERE/db.py" "$svc" "$win" >> "$OUT/dbus.txt" 2>&1
echo "--- actions (KMainWindow) ---" >> "$OUT/dbus.txt"
python3 "$HERE/db.py" "$svc" "$win" org.kde.KMainWindow.actions 2>&1 | tr '\n' ' ' | fold -w 200 >> "$OUT/dbus.txt"; echo >> "$OUT/dbus.txt"
# select file2 through the public FileManager1 API, then ask Dolphin to copy the selection's location
python3 "$HERE/db.py" "$svc" /org/freedesktop/FileManager1 org.freedesktop.FileManager1.ShowItems "as:file://$APPHOME/Downloads/file2.txt" "" >> "$OUT/dbus.txt" 2>&1
sleep 2; shot dolphin-selected
echo "--- activateAction copy_location ---" >> "$OUT/dbus.txt"
python3 "$HERE/db.py" "$svc" "$win" org.kde.KMainWindow.activateAction copy_location >> "$OUT/dbus.txt" 2>&1
sleep 1
echo "--- clipboard (wl-paste) ---" >> "$OUT/dbus.txt"
timeout 3 wl-paste -n >> "$OUT/dbus.txt" 2>&1 || echo "wl-paste failed/absent" >> "$OUT/dbus.txt"
python3 - >> "$OUT/dbus.txt" 2>&1 <<'PY'
from PySide6.QtGui import QGuiApplication
import sys
app = QGuiApplication(sys.argv[:1])
from PySide6.QtCore import QTimer
def go():
    print("Qt clipboard:", repr(QGuiApplication.clipboard().text())); app.quit()
QTimer.singleShot(800, go); app.exec()
PY
