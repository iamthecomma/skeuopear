// Skeuopear tiler (prototype R1J, 2026-12-15). Automatic tiling on KWin's OWN tiles (Workspace.rootTile per desktop
// and screen), so KWin's tile borders, resize handles and Meta+T editor keep working.
//  - placement: "grid" (user's pick, packs D3 + R2-7t: 1-4 fill a 2x2 grid, 4th under the 1st, 5th and 6th halve
//    the bottom quarters side by side; the 7th+ opens floating on top), "dwindle", "columns" (his 25/50/25 KWin layout)
//  - OFF by default (R2-7t); per desktop on/off (Meta+Shift+T): off gives the desktop back its 25/50/25 tiles,
//    windows float. On/off and layout per desktop survive a KWin restart (~/.config/skeuopear-tilerrc, QtCore Settings)
//  - drag a glued window = it floats, the rest close ranks; drop it on the middle of a slot (light glass slot shows
//    where it lands, pack D3 b) = glued there; drop anywhere else = stays floating
//  - keys: swap Meta+Alt+Shift+arrows, move the divider Meta+Ctrl+Alt+arrows, float/glue Meta+Shift+F,
//    next layout Meta+Shift+L, to the main slot Meta+Shift+Return; focus = KWin's own Meta+Alt+arrows
import QtQuick
import QtQuick.Window as QW
import QtQuick.Shapes
import QtCore
import org.kde.kwin
import "layouts.js" as L

Item {
    id: tiler

    property var spaces: ({})          // "desktopId|outputName" -> space
    property var floating: ({})        // internalId -> true: the user floated it, never auto-glue again
    property var hooked: ({})          // internalId -> true: per-window signals connected
    property bool applying: false
    property var drag: null            // { win, space, index } while a window is being dragged
    property var userWidths: parseWidths(KWin.readConfig("userWidths", "0.25,0.5,0.25"))
    property int padding: KWin.readConfig("padding", 4)
    property bool defaultOn: KWin.readConfig("enabledByDefault", false)
    property string defaultLayout: L.canonical(KWin.readConfig("layout", "grid"))
    property int maxTiled: Number(KWin.readConfig("maxTiled", 6))   // automatic placement stops here; more = floating
    property int hardMax: 8                                          // by hand (drag/Meta+Shift+F) up to 8

    // ---------- saved state (per desktop x screen: on/off + layout), survives a KWin restart ----------
    // KWin scripts cannot write kwinrc, so the state lives in its own small ini file through QtCore Settings.
    Settings {
        id: saved
        location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/skeuopear-tilerrc"
        category: "Spaces"
        property string spaces: "{}"                                  // JSON {"<desktop id>|<output>": {on, layout}}
    }
    function savedSpaces() { try { return JSON.parse(saved.spaces) || {}; } catch (e) { return {}; } }
    function saveSpace(sp) {
        var all = savedSpaces();
        all[sp.key] = { on: sp.on, layout: sp.layout };
        saved.spaces = JSON.stringify(all);
        saved.sync();
        log("saved " + sp.key + " on=" + sp.on + " layout=" + sp.layout);
    }

    function log(m) { console.log("skeuopear-tiler: " + m); }
    function parseWidths(s) { var a = String(s).split(",").map(Number); return a.length === 3 ? a : [0.25, 0.5, 0.25]; }
    function wid(w) { return String(w.internalId); }

    // ---------- spaces ----------
    function spaceKey(desktop, output) { return desktop.id + "|" + output.name; }
    function spaceFor(desktop, output) {
        var k = spaceKey(desktop, output);
        if (!spaces[k]) {
            var s = savedSpaces()[k] || {};
            spaces[k] = { key: k, desktop: desktop, output: output, on: s.on !== undefined ? !!s.on : defaultOn,
                          layout: s.layout ? L.canonical(s.layout) : defaultLayout, order: [] };
            if (s.on !== undefined) log("space " + k + " from saved state: on=" + spaces[k].on + " layout=" + spaces[k].layout);
        }
        return spaces[k];
    }
    function winSpace(w) {
        if (!w.desktops || w.desktops.length !== 1 || !w.output) return null;
        return spaceFor(w.desktops[0], w.output);
    }
    function findSpaceOf(w) {
        for (var k in spaces) if (spaces[k].order.indexOf(w) >= 0) return spaces[k];
        return null;
    }
    function eligible(w) {
        return w && w.normalWindow && !w.transient && w.resizeable && !w.fullScreen && !w.skipTaskbar
            && !w.specialWindow && w.desktops && w.desktops.length === 1 && !w.onAllDesktops;
    }

    // ---------- applying a layout to KWin's tiles ----------
    function clearRoot(root) {
        while (root.tiles.length) root.tiles[root.tiles.length - 1].remove();
    }
    function relGeom(R) { return Qt.rect(R.x, R.y, R.width, R.height); }
    function buildTiles(tile, node, R, leafFor, nodes) {
        if (node.win !== undefined) { leafFor[node.win] = tile; nodes.push([tile, R]); return; }
        var kids = tile.split(node.dir);
        var ra, rb;
        if (node.dir === 1) {
            ra = { x: R.x, y: R.y, width: R.width * node.ratio, height: R.height };
            rb = { x: R.x + ra.width, y: R.y, width: R.width - ra.width, height: R.height };
        } else {
            ra = { x: R.x, y: R.y, width: R.width, height: R.height * node.ratio };
            rb = { x: R.x, y: R.y + ra.height, width: R.width, height: R.height - ra.height };
        }
        nodes.push([kids[0], ra]);
        buildTiles(kids[0], node.a, ra, leafFor, nodes);
        buildTiles(kids[1], node.b, rb, leafFor, nodes);
    }
    function visibleOrder(sp) { return sp.order.filter(function (w) { return !w.minimized; }); }
    function aspect(sp) { var g = sp.output.geometry; return g.width / g.height; }

    function relayout(sp) {
        if (!alive(sp.desktop)) return;
        var root = Workspace.rootTile(sp.output, sp.desktop);
        if (!root) { log("no root tile for " + sp.key); return; }
        var wins = visibleOrder(sp);
        applying = true;
        try {
            // minimised windows leave KWin's tiles first, or removing their tile hands them to a neighbour's tile and
            // they get resized while hidden (the app then shows stretched contents when it comes back; seen in R1J t6)
            sp.order.forEach(function (w) { if (w.minimized && w.tile) w.tile = null; });
            clearRoot(root);
            root.padding = padding;
            var tree = L.build(sp.layout, wins.length, aspect(sp), userWidths);
            if (tree) {
                var leafFor = {}, nodes = [];
                buildTiles(root, tree, { x: 0, y: 0, width: 1, height: 1 }, leafFor, nodes);
                for (var i = 0; i < nodes.length; i++) nodes[i][0].relativeGeometry = relGeom(nodes[i][1]);
                for (var j = 0; j < wins.length; j++) { leafFor[j].padding = padding; wins[j].tile = leafFor[j]; }
            }
        } finally { applying = false; }
        log("relayout " + sp.key + " " + sp.layout + " n=" + wins.length + " " + wins.map(function (w) {
            var g = w.frameGeometry; return w.caption + "@" + [Math.round(g.x), Math.round(g.y), Math.round(g.width), Math.round(g.height)].join(",");
        }).join(" "));
    }

    // A desktop can go away under us (skeuopear-fullscreen removes a full-screen window's own Space): its entry then holds a
    // deleted VirtualDesktop and rootTile() throws "Could not convert argument 1" (SPACES1 nested run) -> skip it.
    function alive(d) {
        if (!d) return false;
        var ds = Workspace.desktops;
        for (var i = 0; i < ds.length; i++) if (ds[i] === d) return true;
        return false;
    }

    // The user's own layout (25/50/25 columns, widths from config) back on a desktop whose tiler is off.
    function restoreUserLayout(sp) {
        if (!alive(sp.desktop)) return;
        var root = Workspace.rootTile(sp.output, sp.desktop);
        if (!root) return;
        applying = true;
        try {
            clearRoot(root);
            root.padding = padding;
            var kids = root.split(1);
            var third = kids[1].split(1);                      // same direction as root -> a third column beside it
            var cols = root.tiles, x = 0;
            for (var i = 0; i < cols.length && i < 3; i++) {
                cols[i].relativeGeometry = Qt.rect(x, 0, userWidths[i], 1); x += userWidths[i];
            }
        } finally { applying = false; }
        log("restored user layout on " + sp.key + ": " + root.tiles.length + " columns " + root.tiles.map(function (t) {
            return Math.round(t.relativeGeometry.width * 100); }).join("/"));
    }

    // ---------- windows in and out ----------
    function glue(w, index, auto) {
        var sp = winSpace(w);
        if (!sp || !sp.on || !eligible(w)) return false;
        var n = visibleOrder(sp).filter(function (o) { return o !== w; }).length;
        if (n >= (auto ? maxTiled : hardMax)) {                 // R2-7t: the 7th+ opens floating, on top
            floating[wid(w)] = true;
            Workspace.raiseWindow(w);
            log("full (" + n + " tiled): " + w.caption + " floats on top");
            return false;
        }
        var old = findSpaceOf(w);
        if (old) { old.order.splice(old.order.indexOf(w), 1); if (old !== sp) relayout(old); }
        delete floating[wid(w)];
        if (index === undefined || index < 0 || index > sp.order.length) index = sp.order.length;
        sp.order.splice(index, 0, w);
        relayout(sp);
        return true;
    }
    function unglue(w, keepFloating) {
        var sp = findSpaceOf(w);
        if (keepFloating) floating[wid(w)] = true;
        if (!sp) return;
        sp.order.splice(sp.order.indexOf(w), 1);
        applying = true; w.tile = null; applying = false;
        relayout(sp);
    }
    function consider(w) {
        hook(w);
        if (!eligible(w) || floating[wid(w)]) return;
        var sp = winSpace(w);
        if (sp && sp.on && sp.order.indexOf(w) < 0) glue(w, undefined, true);
    }
    function hook(w) {
        if (!w || hooked[wid(w)]) return;
        hooked[wid(w)] = true;
        w.interactiveMoveResizeStarted.connect(function () { dragStart(w); });
        w.interactiveMoveResizeStepped.connect(function () { dragStep(w); });
        w.interactiveMoveResizeFinished.connect(function () { dragEnd(w); });
        w.minimizedChanged.connect(function () {
            var sp = findSpaceOf(w);
            if (!sp) return;
            if (w.minimized) relayout(sp);
            else later.run(function () { unminimised(w, sp); });   // back: give the app one beat to be shown first
        });
        w.desktopsChanged.connect(function () { moved(w); });
        w.outputChanged.connect(function () { if (!drag) moved(w); });
        w.fullScreenChanged.connect(function () { if (w.fullScreen) unglue(w, false); else consider(w); });
    }
    // A minimised window leaves the grid (visibleOrder), so new windows may fill it meanwhile. Coming back into a full
    // grid (maxTiled others tiled) it FLOATS on top like a 7th window, never as a 7th tile (R3F, rule decided by R1C8:
    // at most 6 tiled per desktop); otherwise it takes its old place.
    function unminimised(w, sp) {
        if (w.minimized || sp.order.indexOf(w) < 0) return;
        var n = visibleOrder(sp).filter(function (o) { return o !== w; }).length;
        if (n >= maxTiled) {
            sp.order.splice(sp.order.indexOf(w), 1);
            floating[wid(w)] = true;
            applying = true; w.tile = null; applying = false;
            Workspace.raiseWindow(w);
            log("full (" + n + " tiled): " + w.caption + " back from minimised, floats on top");
            return;
        }
        relayout(sp);
    }
    function moved(w) {
        var old = findSpaceOf(w), sp = winSpace(w);
        if (old === sp) return;
        if (old) { old.order.splice(old.order.indexOf(w), 1); relayout(old); }
        consider(w);
    }

    // ---------- drag off = float, drag back onto a slot = glue ----------
    function dragStart(w) {
        if (!w.move || !eligible(w)) return;
        var sp = winSpace(w);
        if (!sp || !sp.on) return;
        var p = Workspace.cursorPos;
        drag = { win: w, space: sp, index: -1, start: Qt.point(p.x, p.y), glued: sp.order.indexOf(w) >= 0, floated: false };
    }
    // Glued window: it floats (the others close ranks) only once the pointer has travelled 40 px; a smaller drag
    // is a slip and the window snaps back into its own slot.
    function liftOff(w) {
        var sp = drag.space;
        drag.floated = true;
        if (sp.order.indexOf(w) >= 0) { sp.order.splice(sp.order.indexOf(w), 1); relayout(sp); }
        log("drag: " + w.caption + " floats");
    }
    // Which slot is under the cursor? Only the middle of a slot counts (inner half), so a drop near the edges or
    // over empty desktop leaves the window floating (normal messy window management).
    function dropTarget(sp, p) {
        var g = sp.output.geometry, wins = visibleOrder(sp);
        if (!wins.length) {
            var c = { x: g.x + g.width / 4, y: g.y + g.height / 4, width: g.width / 2, height: g.height / 2 };
            return (p.x >= c.x && p.x < c.x + c.width && p.y >= c.y && p.y < c.y + c.height) ? 0 : -1;
        }
        var R = L.rects(L.build(sp.layout, wins.length, aspect(sp), userWidths), { x: 0, y: 0, width: 1, height: 1 });
        for (var i = 0; i < wins.length; i++) {
            var r = R[i];
            var x0 = g.x + (r.x + r.width / 4) * g.width, y0 = g.y + (r.y + r.height / 4) * g.height;
            if (p.x >= x0 && p.x < x0 + r.width / 2 * g.width && p.y >= y0 && p.y < y0 + r.height / 2 * g.height)
                return sp.order.indexOf(wins[i]);
        }
        return -1;
    }
    function previewRect(sp, w, index) {
        var wins = visibleOrder(sp).slice(), at = Math.min(index, wins.length);
        wins.splice(at, 0, w);
        var r = L.rects(L.build(sp.layout, wins.length, aspect(sp), userWidths), { x: 0, y: 0, width: 1, height: 1 })[at];
        var g = sp.output.geometry;
        return Qt.rect(g.x + r.x * g.width + padding, g.y + r.y * g.height + padding,
                       r.width * g.width - 2 * padding, r.height * g.height - 2 * padding);
    }
    function dragStep(w) {
        if (!drag || drag.win !== w) return;
        var sp = drag.space, p = Workspace.cursorPos;
        if (drag.glued && !drag.floated) {
            if (Math.abs(p.x - drag.start.x) + Math.abs(p.y - drag.start.y) < 40) return;
            liftOff(w);
        }
        var i = dropTarget(sp, p);
        if (i === drag.index) return;
        drag.index = i;
        if (i < 0) { hideGlass(); return; }
        var r = previewRect(sp, w, i);
        showGlass(r);
        log("drag: glass slot " + i + " at " + [r.x, r.y, r.width, r.height].map(Math.round).join(","));
    }
    function dragEnd(w) {
        if (!drag || drag.win !== w) return;
        var d = drag; drag = null; hideGlass();
        if (d.glued && !d.floated) { relayout(d.space); log("drop: " + w.caption + " slip, back in its slot"); return; }
        if (d.index >= 0) { glue(w, d.index); log("drop: " + w.caption + " glued at " + d.index); }
        else { floating[wid(w)] = true; log("drop: " + w.caption + " floating"); }
    }

    // ---------- the glass slot ----------
    property string glassMode: KWin.readConfig("glass", "window")
    function showGlass(r) {
        if (glassMode === "outline") { Workspace.showOutline(r); return; }
        slot.x = r.x; slot.y = r.y; slot.width = r.width; slot.height = r.height; slot.show(); if (drag) Workspace.raiseWindow(drag.win);   // glass under the window being dragged
        log("glass shown visible=" + slot.visible + " visibility=" + slot.visibility + " " + [slot.x, slot.y, slot.width, slot.height].map(Math.round).join(","));
    }
    function hideGlass() { if (glassMode === "outline") Workspace.hideOutline(); else slot.visible = false; }
    property bool debugGlass: false
    ShortcutHandler { name: "Skeuopear Tiler: (debug) show glass"; text: name; sequence: "Meta+Shift+G"
        onActivated: { tiler.debugGlass = !tiler.debugGlass; if (tiler.debugGlass) tiler.showGlass(Qt.rect(200, 150, 600, 400)); else tiler.hideGlass(); } }
    ShortcutHandler { name: "Skeuopear Tiler: (debug) KWin outline"; text: name; sequence: "Meta+Shift+O"
        onActivated: { tiler.debugGlass = !tiler.debugGlass; if (tiler.debugGlass) Workspace.showOutline(Qt.rect(200, 150, 600, 400)); else Workspace.hideOutline(); } }

    Timer {
        id: later
        property var fn: null
        interval: Number(KWin.readConfig("unminimiseDelay", 60))
        function run(f) { fn = f; restart(); }
        onTriggered: if (fn) { var f = fn; fn = null; f(); }
    }

    // ---------- keyboard ----------
    function activeSpace() {
        var w = Workspace.activeWindow;
        var sp = w ? findSpaceOf(w) : null;
        return sp || spaceFor(Workspace.currentDesktop, Workspace.activeScreen);
    }
    function neighbour(sp, w, dx, dy) {          // nearest glued window in that direction (by tile centres)
        var wins = visibleOrder(sp), R = L.rects(L.build(sp.layout, wins.length, aspect(sp), userWidths), { x: 0, y: 0, width: 1, height: 1 });
        var me = R[wins.indexOf(w)], best = null, bestD = 1e9;
        if (!me) return null;
        var cx = me.x + me.width / 2, cy = me.y + me.height / 2;
        for (var i = 0; i < wins.length; i++) {
            if (wins[i] === w) continue;
            var r = R[i], ox = r.x + r.width / 2 - cx, oy = r.y + r.height / 2 - cy;
            var along = ox * dx + oy * dy;
            var overlap = dx ? (r.y < me.y + me.height - 1e-6 && r.y + r.height > me.y + 1e-6)
                             : (r.x < me.x + me.width - 1e-6 && r.x + r.width > me.x + 1e-6);
            if (along <= 1e-6) continue;
            var dist = along + (overlap ? 0 : 10) + Math.abs(dx ? oy : ox) * 0.1;
            if (dist < bestD) { bestD = dist; best = wins[i]; }
        }
        return best;
    }
    function swap(dx, dy) {
        var w = Workspace.activeWindow, sp = w ? findSpaceOf(w) : null;
        if (!sp) return;
        var o = neighbour(sp, w, dx, dy);
        if (!o) return;
        var a = sp.order.indexOf(w), b = sp.order.indexOf(o);
        sp.order[a] = o; sp.order[b] = w;
        relayout(sp);
        log("swap " + w.caption + " <-> " + o.caption);
    }
    function moveDivider(dx, dy) {               // arrow moves the active tile's nearest border that way by 5 %
        var w = Workspace.activeWindow, sp = w ? findSpaceOf(w) : null;
        if (!sp || !w.tile) return;
        var t = w.tile, rg = t.relativeGeometry, step = 0.05 * (dx ? sp.output.geometry.width : sp.output.geometry.height);
        // edge that has a neighbour: prefer the one in the arrow's direction
        var edge;
        if (dx > 0) edge = (rg.x + rg.width < 0.999) ? Qt.RightEdge : Qt.LeftEdge;
        if (dx < 0) edge = (rg.x > 0.001) ? Qt.LeftEdge : Qt.RightEdge;
        if (dy > 0) edge = (rg.y + rg.height < 0.999) ? Qt.BottomEdge : Qt.TopEdge;
        if (dy < 0) edge = (rg.y > 0.001) ? Qt.TopEdge : Qt.BottomEdge;
        var delta = (dx || dy) > 0 ? step : -step;
        t.resizeByPixels(delta, edge);
        var g = w.frameGeometry;
        log("divider " + w.caption + " edge=" + edge + " delta=" + Math.round(delta) + " -> " + [g.x, g.y, g.width, g.height].map(Math.round).join(","));
    }
    function toggleFloat() {
        var w = Workspace.activeWindow;
        if (!w) return;
        if (findSpaceOf(w)) { unglue(w, true); log("float " + w.caption); }
        else if (glue(w)) log("glue " + w.caption);
    }
    function toggleDesktop() {
        var sp = spaceFor(Workspace.currentDesktop, Workspace.activeScreen);
        sp.on = !sp.on;
        if (!sp.on) {
            var ws = sp.order.slice(); sp.order = [];
            applying = true;
            ws.forEach(function (w) {                 // windows stay exactly where they are, now floating
                var g = w.frameGeometry, keep = Qt.rect(g.x, g.y, g.width, g.height);
                w.tile = null; w.frameGeometry = keep;
            });
            applying = false;
            restoreUserLayout(sp);
        } else {
            Workspace.stackingOrder.forEach(function (w) { if (!floating[wid(w)] && winSpace(w) === sp) consider(w); });
            relayout(sp);
        }
        saveSpace(sp);
        log("desktop " + sp.key + " tiler " + (sp.on ? "ON" : "OFF"));
    }
    function nextLayout() {
        var sp = activeSpace();
        sp.layout = L.NAMES[(L.NAMES.indexOf(L.canonical(sp.layout)) + 1) % L.NAMES.length];
        relayout(sp);
        saveSpace(sp);
    }
    function toMain() {
        var w = Workspace.activeWindow, sp = w ? findSpaceOf(w) : null;
        if (!sp) return;
        sp.order.splice(sp.order.indexOf(w), 1); sp.order.unshift(w); relayout(sp);
    }

    ShortcutHandler { name: "Skeuopear Tiler: On/off for this desktop"; text: name; sequence: "Meta+Shift+T"; onActivated: tiler.toggleDesktop() }
    ShortcutHandler { name: "Skeuopear Tiler: Next layout"; text: name; sequence: "Meta+Shift+L"; onActivated: tiler.nextLayout() }
    ShortcutHandler { name: "Skeuopear Tiler: Float or glue window"; text: name; sequence: "Meta+Shift+F"; onActivated: tiler.toggleFloat() }
    ShortcutHandler { name: "Skeuopear Tiler: Window to main slot"; text: name; sequence: "Meta+Shift+Return"; onActivated: tiler.toMain() }
    ShortcutHandler { name: "Skeuopear Tiler: Swap left"; text: name; sequence: "Meta+Alt+Shift+Left"; onActivated: tiler.swap(-1, 0) }
    ShortcutHandler { name: "Skeuopear Tiler: Swap right"; text: name; sequence: "Meta+Alt+Shift+Right"; onActivated: tiler.swap(1, 0) }
    ShortcutHandler { name: "Skeuopear Tiler: Swap up"; text: name; sequence: "Meta+Alt+Shift+Up"; onActivated: tiler.swap(0, -1) }
    ShortcutHandler { name: "Skeuopear Tiler: Swap down"; text: name; sequence: "Meta+Alt+Shift+Down"; onActivated: tiler.swap(0, 1) }
    ShortcutHandler { name: "Skeuopear Tiler: Divider left"; text: name; sequence: "Meta+Ctrl+Alt+Left"; onActivated: tiler.moveDivider(-1, 0) }
    ShortcutHandler { name: "Skeuopear Tiler: Divider right"; text: name; sequence: "Meta+Ctrl+Alt+Right"; onActivated: tiler.moveDivider(1, 0) }
    ShortcutHandler { name: "Skeuopear Tiler: Divider up"; text: name; sequence: "Meta+Ctrl+Alt+Up"; onActivated: tiler.moveDivider(0, -1) }
    ShortcutHandler { name: "Skeuopear Tiler: Divider down"; text: name; sequence: "Meta+Ctrl+Alt+Down"; onActivated: tiler.moveDivider(0, 1) }

    Connections {
        target: Workspace
        function onWindowAdded(w) { tiler.consider(w); }
        function onWindowRemoved(w) {
            var sp = tiler.findSpaceOf(w);
            delete tiler.hooked[tiler.wid(w)]; delete tiler.floating[tiler.wid(w)];
            if (tiler.drag && tiler.drag.win === w) { tiler.drag = null; tiler.hideGlass(); }
            if (sp) { sp.order.splice(sp.order.indexOf(w), 1); tiler.relayout(sp); }
        }
    }

    // The light glass slot (pack D3 "colar" b): white 16 % glass + a fine dashed rim, where the window will land.
    QW.Window {
        id: slot
        visible: false
        flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowTransparentForInput
               | Qt.WindowDoesNotAcceptFocus
        color: "transparent"
        Rectangle { anchors.fill: parent; radius: 6; color: Qt.rgba(1, 1, 1, 0.16) }
        Shape {
            anchors.fill: parent; anchors.margins: 2
            ShapePath {
                strokeColor: Qt.rgba(1, 1, 1, 0.5); strokeWidth: 1.5; strokeStyle: ShapePath.DashLine; dashPattern: [4, 3]
                fillColor: "transparent"
                PathRectangle { x: 0; y: 0; width: slot.width - 4; height: slot.height - 4; radius: 6 }
            }
        }
    }

    Component.onCompleted: {
        log("loaded (layout " + defaultLayout + ", on by default " + defaultOn + ", widths " + userWidths.join("/") + ")");
        Workspace.stackingOrder.forEach(function (w) { consider(w); });
    }
    Component.onDestruction: {                       // script switched off: every desktop gets the user's columns back
        for (var k in spaces) { spaces[k].order.forEach(function (w) { w.tile = null; }); restoreUserLayout(spaces[k]); }
    }
}
