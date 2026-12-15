# dump.sh LABEL: one line per normal window: caption, frame geometry, tiled?
python3 $K/kw.py js 'print("DUMP '"$1"' " + workspace.stackingOrder.filter(function(w){return w.normalWindow;}).map(function(w){ var g=w.frameGeometry; return w.caption.replace(/ .*/,"")+"="+[g.x,g.y,g.width,g.height].map(Math.round).join(",")+(w.tile?"T":"F"); }).join(" "));'
