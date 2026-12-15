# R1I2 debug 3: when does the Dock show? left strip shots over time + KWin's stacking
bg
dock --edge left --skin mountainlion
for t in 0 5 10 20; do shot t$t 0 0 200 1800; kjs 'console.log("T'$t'", workspace.stackingOrder.map(w => w.resourceClass + ":" + w.layer + ":" + w.frameGeometry.width + "x" + w.frameGeometry.height + ":" + w.opacity).join(" | "))'; sleep 5; done
undock
