# R1I item 4: what Dolphin exposes on D-Bus for a hook-free hand-over (nested, demo files only)
for i in 1 2 3; do echo demo > "$APPHOME/Downloads/file$i.txt"; done
mkdir -p "$APPHOME/Downloads/bigdir" "$APPHOME/Downloads/bigdir2"
for i in $(seq 2000); do echo "$i" > "$APPHOME/Downloads/bigdir/f$i"; done
for d in $(seq 30); do mkdir -p "$APPHOME/Downloads/bigdir2/d$d"; (cd "$APPHOME/Downloads/bigdir2/d$d" && seq 1000 | xargs touch); done  # 30k files: delete lasts > 0.5 s
printf '[Confirmations]\nConfirmDelete=false\nConfirmTrash=false\n' > "$XDG_CONFIG_HOME/kiorc"
# own the job tracker before Dolphin starts (no plasmashell here): every KIO job Dolphin runs is reported to it
python3 "$HERE/jobwatch.py" "$OUT/jobs.log" & NPIDS="$NPIDS $!"; sleep 1.5
QT_FORCE_STDERR_LOGGING=1 dolphin --new-window "$APPHOME/Downloads" >"$OUT/dolphin.log" 2>&1 & DPID=$!; NPIDS="$NPIDS $DPID"; sleep 6
for i in $(seq 40); do python3 "$HERE/db.py" > "$OUT/names.txt" 2>&1; grep -qE "^org\.kde\.dolphin" "$OUT/names.txt" && break; sleep 1; done
echo "dolphin name after ~$((6+i))s" > "$OUT/wait.txt"
svc=$(grep -oE "^org\.kde\.dolphin(-[0-9]+)?$" "$OUT/names.txt" | head -1); echo "service: $svc (all names: names.txt)" > "$OUT/dbus.txt"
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

# hand-over proof: Dolphin trashes bigdir through its own action (we only select + activate over D-Bus); the tracker sees it
echo "--- trash bigdir via movetotrash ---" >> "$OUT/dbus.txt"
python3 "$HERE/db.py" "$svc" /org/freedesktop/FileManager1 org.freedesktop.FileManager1.ShowItems "as:file://$APPHOME/Downloads/bigdir" "" >> "$OUT/dbus.txt" 2>&1
sleep 1.5; python3 "$HERE/db.py" "$svc" "$win" org.kde.KMainWindow.activateAction movetotrash >> "$OUT/dbus.txt" 2>&1
sleep 4; shot dolphin-after-trash
echo "--- permanent delete bigdir2 via deletefile action ---" >> "$OUT/dbus.txt"
python3 "$HERE/db.py" "$svc" /org/freedesktop/FileManager1 org.freedesktop.FileManager1.ShowItems "as:file://$APPHOME/Downloads/bigdir2" "" >> "$OUT/dbus.txt" 2>&1
sleep 1.5; python3 "$HERE/db.py" "$svc" "$win" org.kde.KMainWindow.activateAction deletefile >> "$OUT/dbus.txt" 2>&1
sleep 4; shot dolphin-after-delete
ls "$APPHOME/Downloads" > "$OUT/downloads-after.txt"; ls "$XDG_DATA_HOME/Trash/files" > "$OUT/trash-after.txt" 2>&1
