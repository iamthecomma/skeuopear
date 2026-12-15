# R1I2 debug: what KWin sees of the Dock (window list → kwin.log "WIN" lines)
bg
dock --edge left --skin mountainlion; sleep 8; shot dbg-left
kjs 'for (const w of workspace.windowList()) console.log("WIN", w.resourceClass, w.caption, w.frameGeometry.x, w.frameGeometry.y, w.frameGeometry.width, w.frameGeometry.height, "dock="+w.dock, "hidden="+w.hidden, "opacity="+w.opacity);'
sleep 1; undock
