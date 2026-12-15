# list KWin's windows (stacking order, bottom first) into kwin.log: "WIN class caption layer geometry"
kwinwindows() {
  printf '%s\n' 'for (const w of workspace.stackingOrder) print("WIN", w.resourceClass, "|", w.caption, "| layer", w.layer, "|", w.frameGeometry.x, w.frameGeometry.y, w.frameGeometry.width, w.frameGeometry.height, "| dock", w.dock, "normal", w.normalWindow);' > "$OUT/kwin-q.js"
  local id
  id=$(gdbus call --session -d org.kde.KWin -o /Scripting -m org.kde.kwin.Scripting.loadScript "$OUT/kwin-q.js" "q$RANDOM" | grep -o '[0-9]\+' | head -1)
  gdbus call --session -d org.kde.KWin -o "/Scripting/Script$id" -m org.kde.kwin.Script.run >/dev/null
  sleep 0.5
}
