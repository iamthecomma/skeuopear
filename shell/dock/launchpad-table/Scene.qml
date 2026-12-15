// Launchpad 'table and cloth' preview scene (R1LP 2026-12-15). Driven by render.py: set `mode` + `t` (real s).
// Variants: felt "green"|"blue"; entry "cloth" (stones ride the cloth down and slide on when it stops) or "dock"
// (cloth comes down empty, stones are shot out of the Launchpad Dock icon and slide to their places).
// Everything is plain QtQuick + physics.js: the same file can live in macdock's qml/launchpad/.
import QtQuick
import "physics.js" as Phys

Item {
    id: root
    width: 1280; height: 800
    property url assets
    property var meta
    property string felt: "green"
    property string entry: "cloth"
    property bool nearFirst: false      // test only: launch order that makes stones hit each other
    property real speed: 0.8            // x0.8 of Mac timing (DECIDED RUN1 motion)
    property string mode: "open"        // "open" | "close"
    property real t: 0                  // real seconds since this mode started
    readonly property real td: t / speed   // design time

    // ---- geometry
    readonly property real railTop: 728
    readonly property var boardC: Qt.point(640, 285)   // sunk board: wood 40 top, 90 sides, 72 bottom (rail)
    readonly property real boardMin: 0.86
    property var apps: []
    property var dockApps: []
    property var grid: []
    readonly property point dockIcon: Qt.point(640 + (1 - 4) * 60, 772)

    // ---- results the harness reads
    property real solveMs: 0
    property real maxErr: 0
    property int iterations: 0
    property real maxRot: 0
    property real openDuration: 1     // real s until the last label is in
    property real closeDuration: 1

    property var openTracks: []
    property var closeTracks: []
    property var restAt: []
    property var cloth
    property var clothClose
    property real lastRest: 0
    property int hits: 0
    readonly property real clothEnd: cloth ? cloth.end : 0
    function statsJson() {   // for stats.py: tracks, rest times, cloth edge sampled like the tracks
        var cy = []; for (var k = 0; k * Phys.SAMPLE <= cloth.end; k++) cy.push(cloth.y(k * Phys.SAMPLE));
        return JSON.stringify({ tracks: openTracks, rest: restAt, clothY: cy, hits: hits });
    }

    function load() {
        var m = meta;                  // chips.json (macdock: from C++ after the icon scan)
        dockApps = m.dock;
        var g = [];
        for (var i = 0; i < m.apps.length; i++) g.push({ x: 640 + (i % 7 - 3) * 150, y: 92 + Math.floor(i / 7) * 128 });
        grid = g;
        var t0 = Date.now(), res, i2;
        if (entry === "cloth") {
            cloth = Phys.clothProfile({ start: 0.26, y0: 0, y1: 736, a1: 30000, vmax: 2600, a2: 12000, vstop: 1550 });
            res = Phys.solve(g, cloth, 1.4, "ride", { travel: 736, muMin: 0.34, muMax: 0.48, spin: 0.10, seed: 3 });
        } else {
            cloth = Phys.clothProfile({ start: 0.24, y0: 0, y1: 736, a1: 34000, vmax: 3200, a2: 16000, vstop: 1500 });
            // farthest first, 8 ms apart: they all arrive about together
            var order = g.map(function (p, k) { return k; }).sort(function (a, b) {
                return (nearFirst ? -1 : 1) * (Math.hypot(g[b].x - dockIcon.x, g[b].y - dockIcon.y) - Math.hypot(g[a].x - dockIcon.x, g[a].y - dockIcon.y)); });
            var launch = []; for (i2 = 0; i2 < order.length; i2++) launch[order[i2]] = cloth.end - 0.06 + i2 * 0.008;
            launchTimes = launch;
            res = Phys.solve(g, cloth, 1.6, "throw", { dock: { x: dockIcon.x, y: dockIcon.y }, launch: launch,
                                                      muMin: 0.30, muMax: 0.40, spin: 0.35, seed: 5, iters: 12 });
        }
        solveMs = Date.now() - t0; hits = Phys.lastHits;
        maxErr = res.maxErr; iterations = res.iterations; maxRot = res.maxRot;
        openTracks = res.tracks.map(function (s) { return s.track; });
        var lr = 0; restAt = res.tracks.map(function (s) { lr = Math.max(lr, s.rest); return s.rest; });
        lastRest = lr;
        openDuration = (lr + 0.16) * speed;
        clothClose = Phys.clothUp({ start: 0, y0: 736, a1: 26000, vmax: 2800 });
        var stones = g.map(function (p, k) { return { x: p.x, y: p.y, mu: res.tracks[k].mu, spin: 0 }; });
        var cres = Phys.simulate(stones, clothClose, 0.7, "ride");
        closeTracks = cres.map(function (s) { return s.track; });
        closeDuration = 0.62 * speed;
        apps = m.apps;
    }
    Component.onCompleted: load()

    // ---- derived per frame
    // desktop drop: falls (g) into the recess, one small bounce (restitution 0.25)
    function dropH(u) {
        var gg = 41.3, t1 = Math.sqrt(2 / gg);
        if (u <= 0) return 1;
        if (u < t1) return 1 - 0.5 * gg * u * u;
        var v = gg * t1 * 0.25, u2 = u - t1, h = v * u2 - 0.5 * gg * u2 * u2;
        return Math.max(0, h);
    }
    readonly property real clothEdge: mode === "open" ? (cloth ? cloth.y(td) : 0) : (clothClose ? Math.max(-20, clothClose.y(td)) : 0)
    readonly property real boardH: mode === "open" ? dropH(td) : Math.max(0, Math.min(1, (td - 0.16) / 0.28)) * Math.max(0, Math.min(1, (td - 0.16) / 0.28)) * (3 - 2 * Math.max(0, Math.min(1, (td - 0.16) / 0.28))) // smoothstep rise
    readonly property real boardScale: boardMin + (1 - boardMin) * boardH
    readonly property real chrome: mode === "open" ? Math.max(0, Math.min(1, (td - lastRest) / 0.16)) : Math.max(0, 1 - td / 0.08)

    // ---- table (wood, PLACEHOLDER texture) with the desktop board sunk into it
    Image { anchors.fill: parent; source: assets + "/wood.png" }
    Item {
        id: board
        width: 1280; height: 800
        transform: Scale { origin.x: boardC.x; origin.y: boardC.y; xScale: root.boardScale; yScale: root.boardScale }
        Image { anchors.fill: parent; source: assets + "/wallpaper.png" }
        Rectangle { anchors.fill: parent; color: "black"; opacity: 0.38 * (1 - root.boardH) }
        // recess walls: shadow on the top/left (light from upper-left), lighter on the bottom/right
        Rectangle { width: parent.width; height: 26; opacity: 1 - root.boardH
            gradient: Gradient { GradientStop { position: 0; color: "#c0000000" } GradientStop { position: 1; color: "#00000000" } } }
        Rectangle { width: 26; height: parent.height; opacity: 1 - root.boardH
            gradient: Gradient { orientation: Gradient.Horizontal
                GradientStop { position: 0; color: "#a0000000" } GradientStop { position: 1; color: "#00000000" } } }
        Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 3; color: "#30ffffff"; opacity: 1 - root.boardH }
    }

    // ---- the cloth (felt to the edge on top/left/right), its leading hem and the shadow it casts ahead
    Item {
        id: clothItem
        width: 1280; height: 800
        y: root.clothEdge - 800
        Rectangle { y: 800; width: parent.width; height: 22
            gradient: Gradient { GradientStop { position: 0; color: "#90000000" } GradientStop { position: 1; color: "#00000000" } } }
        Image { anchors.fill: parent; source: assets + "/felt-" + root.felt + ".png" }
    }
    Item {          // fixed light, only where the cloth is
        width: 1280; height: Math.max(0, root.clothEdge); clip: true
        Image { width: 1280; height: 800; source: assets + "/light.png" }
    }

    // ---- stones
    Repeater {
        model: root.apps.length
        delegate: Item {
            id: st
            required property int index
            readonly property var app: root.apps[index]
            readonly property bool open: root.mode === "open"
            readonly property var p: open ? Phys.at(root.openTracks[index], root.td, root.grid[index].x, root.grid[index].y, root.lastRest)
                                          : Phys.at(root.closeTracks[index], root.td)
            // emerging from the Dock icon (entry "dock"): small, airborne (shadow farther), fading in
            readonly property real launchT: (root.entry === "dock" && open) ? root.openTracksLaunch(index) : -1
            readonly property real em: launchT < 0 ? 1 : Math.max(0, Math.min(1, (root.td - launchT) / Phys.EMERGE))
            visible: launchT < 0 || root.td >= launchT
            x: p.x; y: p.y
            Image { source: root.assets + "/shadow.png"; x: -68 + 10 + 18 * (1 - st.em); y: -68 + 14 + 26 * (1 - st.em)
                    opacity: 0.62 * st.em; scale: 0.4 + 0.6 * st.em }
            Image { source: root.assets + "/shadow.png"; x: -68 + 2; y: -68 + 3; opacity: 0.55 * st.em * st.em; scale: 0.94 }
            Item {
                width: 88; height: 88; x: -44; y: -44
                scale: 0.35 + 0.65 * st.em; opacity: Math.min(1, st.em * 2)
                Image { source: root.assets + "/chips/" + st.app.name + "-body.png" }
                Item { width: 88; height: 88; rotation: st.p.th * 180 / Math.PI
                    Image { source: root.assets + "/chips/" + st.app.name + "-top.png" }
                    Image { source: root.assets + "/icons/" + st.app.name + ".png"; x: 20; y: 20 } }
            }
            Text {
                text: st.app.label; color: "white"; font.pixelSize: 12; font.family: "Inter"
                style: Text.Raised; styleColor: "#c0000000"
                anchors.horizontalCenter: parent.left; y: 48
                opacity: st.open ? Math.max(0, Math.min(1, (root.td - root.restAt[st.index]) / 0.12)) : root.chrome
            }
        }
    }
    function openTracksLaunch(i) { return root.launchTimes.length ? root.launchTimes[i] : -1 }
    property var launchTimes: []

    // ---- the rail: the only wood once the cloth is in (bottom), in front of the cloth's hem
    readonly property real boardBottom: boardC.y + (800 - boardC.y) * boardScale
    Item {          // hidden under the desktop until it has sunk below the rail
        y: Math.max(root.railTop, root.boardBottom); width: 1280; height: Math.max(0, 800 - y); clip: true
        Image { y: -parent.y; source: assets + "/wood.png" }
        Rectangle { width: parent.width; height: 3; color: "#50ffffff" }
        Rectangle { y: 3; width: parent.width; height: 10
            gradient: Gradient { GradientStop { position: 0; color: "#30ffffff" } GradientStop { position: 1; color: "#00ffffff" } } }
        Rectangle { anchors.fill: parent
            gradient: Gradient { orientation: Gradient.Horizontal
                GradientStop { position: 0; color: "#00000000" } GradientStop { position: 1; color: "#60000000" } } }
    }
    Rectangle { y: root.railTop - 8; width: 1280; height: 8; opacity: Math.min(1, Math.max(0, (root.clothEdge - 600) / 100))
        gradient: Gradient { GradientStop { position: 0; color: "#00000000" } GradientStop { position: 1; color: "#70000000" } } }

    // ---- search field + page dots (fade in once the stones rest)
    Rectangle { x: 640 - 110; y: 18; width: 220; height: 24; radius: 12; color: "#40000000"; border.color: "#40ffffff"
        opacity: root.chrome
        Text { anchors.centerIn: parent; text: "Search"; color: "#b0ffffff"; font.pixelSize: 12 } }
    Row { x: 640 - 20; y: 702; spacing: 10; opacity: root.chrome
        Repeater { model: 3; Rectangle { width: 7; height: 7; radius: 3.5; color: index === 0 ? "#e0ffffff" : "#60ffffff" } } }

    // ---- the Dock stays above Launchpad (ARCHITECTURE)
    Item {
        y: 744; width: 1280; height: 56
        Rectangle { x: 640 - 290; y: 14; width: 580; height: 42; radius: 6; color: "#90202226"; border.color: "#50ffffff" }
        Repeater {
            model: root.dockApps
            Image { required property int index; required property var modelData
                    source: root.assets + "/icons/" + modelData + ".png"; x: 640 + (index - 4) * 60 - 24; y: 4 }
        }
    }
}
