// macdock — the Dock: a slab on the left edge, centred in the space under the menu bar, holding the app places,
// an engraved divider, the Downloads stack and the Trash. Everything to the slab's right (labels, the stack's
// popup) is drawn in the same window, only as wide as that needs (see `reach`); clicks pass through wherever nothing
// is drawn.
import QtQuick
import QtQuick.Window
import "launchpad"

Item {
    id: root
    width: 600
    height: 800

    property Skin skin: Skin { name: skinName }

    // ---- the edge (pack D3: left, right AND bottom must work; the user's own Dock is on the left) --------------
    // Everything below is laid out as the left-edge Dock (x = away from the edge, y = along it); one transform puts it
    // on the chosen edge, and icons/text are turned back upright (mirror for right, +90 deg for bottom). The launch
    // light stays on the screen-edge side and labels on the inner side, as on the Mac.
    readonly property string edge: dockWindow.edge
    readonly property bool mirrored: edge === "right"
    readonly property real upright: edge === "bottom" ? 90 : 0
    readonly property real along: edge === "bottom" ? width : height       // length of the edge the Dock sits on
    readonly property real across: edge === "bottom" ? height : width      // window extent away from the edge
    transform: [
        Scale { xScale: root.mirrored ? -1 : 1; origin.x: root.width / 2 },
        Rotation { angle: root.edge === "bottom" ? -90 : 0; origin.x: 0; origin.y: 0 },
        Translate { y: root.edge === "bottom" ? root.height : 0 }
    ]

    // sizes: 49 px thick (the Plasma Dock's, measured 2026-11-25, so windows keep their places)
    // ONE padding model for every edge (review 2, R2-7): the icon box sits centred across the slab, `pad` from the slab's
    // edge on both sides, and the first and last icon are `pad` from the slab's ends too. The launch light sits inside
    // the outer pad, on the screen-edge side. (Before: a 6 px light lane pushed the icons 5 px from the inner edge, the
    // Trash's ring touched it, and the ends had 14 px: left/right/bottom all looked off.)
    readonly property int thickness: dockWindow.thickness
    readonly property int slabWidth: thickness - 1
    readonly property int pad: 8
    readonly property real lightX: 3
    readonly property real iconX: slabWidth / 2
    readonly property int margin: 9              // between the slab and the menu bar / the screen's bottom
    readonly property int fullPlace: 44
    readonly property real iconShare: 0.727      // icon size / place size (32 of 44 at full size)
    readonly property int dividerHeight: 13
    // shrink to fit when crowded (the Mac's behaviour): every place the same size, the Launchpad's too
    // places counted by how open they are: a place opening or closing counts by its fraction, so the fit and the
    // place move together in ONE motion (counting whole places made a closing app shrink first, then every icon
    // grow back after its row went: nested frame capture, 2026-11-25)
    readonly property real appearTotal: {
        let s = 0;
        for (let i = 0; i < col.children.length; ++i) {
            const c = col.children[i];
            if (c.appear !== undefined) s += c.appear;
        }
        return s;
    }
    readonly property real places: appearTotal + 2
    // the length the places and both ends share: places * place + 2 * ends, where ends = pad - (place - icon) / 2
    readonly property real room: along - dockWindow.topInset - 2 * margin - dividerHeight
    // continuous, so a crowded Dock re-fits in one smooth motion; each icon snaps its own position to whole pixels
    // (DockItem), so they stay sharp without the column stepping as a block
    readonly property real place: Math.max(20, Math.min(fullPlace, (room - 2 * pad) / Math.max(1, places - (1 - iconShare))))
    // BUGW5 (2026-12-18, his screen at 1.75): sizes and positions snap to DEVICE pixels, not logical ones. At a fractional
    // scale a whole logical pixel (3 -> 5.25 px) puts the texture between device pixels and the GPU blends it soft.
    readonly property real dpr: Screen.devicePixelRatio > 0 ? Screen.devicePixelRatio : 1
    function snap(v) { return Math.round(v * dpr) / dpr; }
    // an even number of device pixels (centred on a whole pixel), in logical units
    function evenPx(v) { const p = Math.round(v * dpr); return (p % 2 ? p + 1 : p) / dpr; }
    readonly property real iconSize: evenPx(place * iconShare)
    // from the slab's end to the first place's edge: the icon then sits `pad` from the end, as from the sides
    readonly property real ends: Math.max(0, pad - (place - iconSize) / 2)
    // rasterised once at the full-size icon's DEVICE size (56 px at 1.75), so at rest the GPU draws it 1:1; it only
    // shrinks (mipmapped) while the Dock is crowded. Was a fixed 64: 64 -> 56 trilinear = soft at 1.75 (BUGW5).
    readonly property int iconSource: Math.round(evenPx(fullPlace * iconShare) * dpr)

    // the column of places, centred in the free height (grows and shrinks from its centre, like the Mac's side Dock)
    readonly property real colHeight: col.height
    readonly property real slabHeight: colHeight + 2 * ends + gapExtra
    readonly property real colY: snap(Math.max(dockWindow.topInset + margin + ends,
                                          dockWindow.topInset + (along - dockWindow.topInset - slabHeight) / 2 + ends))

    // no animation for what is already there when the Dock starts
    property bool settled: false
    Timer { interval: 1200; running: true; onTriggered: { root.settled = true; root.dumpPlaces(); } }
    // MACDOCK_DUMP=1: every place's centre in the log ("macdock-pos ID X Y"), for the nested tests' pointer
    function dumpPlaces() {
        if (!dumpPositions) return;
        for (let i = 0; i < col.children.length; ++i) {
            const c = col.children[i];
            const id = c.appId !== undefined ? c.appId : (c === stackIcon ? "stack" : (c.full !== undefined ? "trash" : ""));
            // in screen coordinates: the window starts below the menu bar (Wayland does not tell a window where it is)
            // window coordinates through the edge transform, then screen: left/right windows start below the menu
            // bar (Wayland does not tell a window where it is), the bottom window ends at the screen's bottom
            const w = root.mapToItem(null, root.iconX, root.colY + c.y + c.height / 2);
            const sx = root.edge === "right" ? Screen.width - root.width + w.x : w.x;
            const sy = root.edge === "bottom" ? Screen.height - root.height + w.y : Screen.height - root.height + w.y;
            if (id) console.info("macdock-pos", id, Math.round(sx), Math.round(sy));
        }
    }
    onColHeightChanged: dumpTimer.restart()
    Connections {
        target: dockModel
        function onRowsMoved() { dumpTimer.restart(); }
    }
    Timer { id: dumpTimer; interval: 600; onTriggered: root.dumpPlaces() }

    // ---- the slab --------------------------------------------------------------------------------------------
    // ONE rounded shape (SV1 complaint "Dock artifacts top/bottom", D3 analysis): the old slab stacked three 1 px rings
    // (outer shadow, bright edge, inner rim) that read as a double/triple line at the rounded ends, on half pixels
    // (fractional slab height), with an unclipped texture poking past the corners. Now: one fill + one edge line,
    // every coordinate on whole pixels, the texture kept inside the straight part.
    readonly property int slabY: Math.round(root.colY - root.ends)
    readonly property int slabLen: Math.round(root.colY + root.colHeight + root.gapExtra + root.ends) - slabY
    Rectangle {
        id: slab
        x: -root.skin.radius
        y: root.slabY
        width: root.slabWidth + root.skin.radius
        height: root.slabLen
        radius: root.skin.radius
        antialiasing: true
        border.color: root.skin.edge
        border.width: 1
        gradient: Gradient {
            GradientStop { position: 0; color: root.skin.slabTop }
            GradientStop { position: 0.5; color: root.skin.slabMid }
            GradientStop { position: 1; color: root.skin.slabBottom }
        }
        Image { // Pearluminium: faint brushed grain, only where the slab is straight (never past the rounded ends)
            visible: root.skin.brushed
            x: root.skin.radius + 1
            y: root.skin.radius
            width: parent.width - root.skin.radius - 2 - 1
            height: parent.height - 2 * root.skin.radius
            source: root.skin.brushed ? "qrc:/art/brushed.png" : ""
            fillMode: Image.Tile
            opacity: 0.35
        }
        // the Dock's own menu (FEAT1, R2-10 sozinho.3): right click on the divider or the slab's ends, as on the
        // Mac (the places above take their own clicks)
        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.RightButton
            onClicked: mouse => {
                const p = mapToItem(null, root.slabWidth + root.skin.radius, mouse.y);
                dockModel.showDockMenu(Math.round(p.x), Math.round(p.y));
            }
        }
    }

    // ---- the places ------------------------------------------------------------------------------------------
    // ---- apps dragged in from elsewhere (Kickoff, KRunner, Spotlight, Dolphin): kept where they are let go ----
    // (C6, user 2026-12-18). Under the places: a file dragged onto an app's icon still goes to that app.
    property int dropGap: -1          // the gap between places the app would land in, -1 = no app over the Dock
    // where it will land, the Mac way (FEAT1, BUGW3 leftover): the places from the gap on slide one place along and
    // the slab grows by one, so an empty place opens where the app will go (was: a thin white bar)
    readonly property real gapTarget: dropGap >= 0 ? place : 0
    property real gapExtra: gapTarget
    Behavior on gapExtra { NumberAnimation { duration: Motion.sweepDuration; easing.type: Motion.sweepEasing } }
    function gapShift(i) { return dropGap >= 0 && i >= dropGap ? place : 0; }
    function gapAt(y) {
        let k = (y - colY) / place;
        if (dropGap >= 0) {               // the open gap is one place long: inside it, stay; past it, count it out
            if (k >= dropGap && k <= dropGap + 1) return dropGap;
            if (k > dropGap + 1) k -= 1;
        }
        return Math.max(0, Math.min(dockModel.count, Math.round(k)));
    }
    DropArea {
        id: appDrop
        x: 0
        y: root.slabY - root.pad
        width: root.thickness
        height: root.slabLen + 2 * root.pad
        property bool apps: false
        onEntered: drag => {
            const urls = drag.urls.map(u => u.toString());
            apps = urls.length > 0 && dockModel.isApps(urls);
            drag.accepted = drag.hasUrls && (apps || urls.length === 0);   // Wayland: URLs may come only with the drop
            root.dropGap = apps ? root.gapAt(drag.y + y) : -1;
        }
        onPositionChanged: drag => { if (apps) root.dropGap = root.gapAt(drag.y + y); }
        onExited: root.dropGap = -1
        onDropped: drop => {
            const row = root.gapAt(drop.y + y);
            root.dropGap = -1;
            if (dumpPositions) console.info("macdock-drop slab", JSON.stringify(drop.urls.map(u => u.toString())));
            if (dockModel.addApps(drop.urls.map(u => u.toString()), row)) {
                drop.acceptProposedAction();
            }
        }
    }
    // ---- an app carried from Launchpad (KEEP1, user 2026-12-18): Launchpad's own pointer, not a Qt drag, so it
    // comes through `shared` (LaunchpadWindow.qml overDockAt): over the Dock the gap opens as for any app dragged in,
    // and the app is kept there when let go (a copy: Launchpad's grid is not changed). An app already in the Dock goes
    // where it is let go (addApps), as from Kickoff.
    property string padApp: ""
    property string padChecked: ""
    property bool padIsApp: false
    function padDragged(json) {
        let over = false, row = -1;
        const d = json ? JSON.parse(json) : null;
        if (d && d.id && d.id !== padChecked) {   // once per carried app, not per pointer move
            padChecked = d.id;
            padIsApp = dockModel.isApps([d.id]);
        }
        if (d && d.id && padIsApp) {
            const ox = dockWindow.edge === "right" ? Screen.width - dockWindow.width : 0;
            const oy = Screen.height - dockWindow.height;
            const p = root.mapFromItem(null, d.x - ox, d.y - oy);     // through the edge transform
            over = p.x >= appDrop.x && p.x <= appDrop.x + appDrop.width
                && p.y >= appDrop.y && p.y <= appDrop.y + appDrop.height;
            if (over) row = root.gapAt(p.y);
        }
        padApp = over ? d.id : "";
        root.dropGap = row;
        shared.padOverDock = over;
    }
    function padDropped(json) {
        const d = json ? JSON.parse(json) : null;
        const row = root.dropGap >= 0 ? root.dropGap : dockModel.count;
        const app = padApp;
        padApp = "";
        root.dropGap = -1;
        shared.padOverDock = false;
        if (d && app && app === d.id) {
            if (dumpPositions) console.info("macdock-drop launchpad", app, "row", row);
            dockModel.addApps([app], row);
        }
    }
    Connections {
        target: shared
        function onValueChanged(key, value) {
            if (key === "padDrag") root.padDragged(value);
            else if (key === "padDrop") root.padDropped(value);
        }
    }
    Column {
        id: col
        x: 0
        y: root.colY
        // L11 (user 2026-12-18 "icons move too abruptly when reordering"): the other icons slide out of the way
        // (render-thread animator, the shared sweep: 240 ms OutCubic) — only while dragging, so places that open and
        // close keep their own continuous motion
        move: root.dragId !== "" ? shift : null
        Transition {
            id: shift
            YAnimator { duration: Motion.sweepDuration; easing.type: Motion.sweepEasing }
        }
        Repeater {
            model: dockModel
            delegate: DockItem { dock: root }
        }
        Item { // the divider: an engraved line across the slab
            transform: Translate { y: root.gapShift(dockModel.count); Behavior on y { NumberAnimation { duration: Motion.sweepDuration; easing.type: Motion.sweepEasing } } }
            width: root.thickness
            height: root.dividerHeight
            Rectangle { x: 9; width: root.slabWidth - 18; y: 6; height: 1; color: root.skin.dividerDark }
            Rectangle { x: 9; width: root.slabWidth - 18; y: 7; height: 1; color: root.skin.dividerLight }
        }
        StackIcon {
            id: stackIcon
            dock: root
            transform: Translate { y: root.gapShift(dockModel.count); Behavior on y { NumberAnimation { duration: Motion.sweepDuration; easing.type: Motion.sweepEasing } } }
            displayAs: downloads.displayAs
            onToggled: root.stackOpen = !root.stackOpen
        }
        TrashIcon {
            dock: root
            transform: Translate { y: root.gapShift(dockModel.count); Behavior on y { NumberAnimation { duration: Motion.sweepDuration; easing.type: Motion.sweepEasing } } }
        }
    }

    // ---- drag to reorder -------------------------------------------------------------------------------------
    property string dragId: ""
    property int dragRow: -1
    function beginDrag(id, iconName, row) {
        dragId = id;
        dragRow = row;
        ghost.source = "image://icon/" + encodeURIComponent(iconName);
    }
    // dragged off the Dock (a little past its edge) and let go: the app leaves the Dock, as on the Mac
    readonly property int removeDistance: 40
    property bool dragOff: false
    function dragTo(x, y) {
        if (dumpPositions) console.info("macdock-drag", dragId, dragRow, x, y, Math.floor((y - colY) / place));
        ghost.y = y - ghost.height / 2;
        dragOff = x > thickness + removeDistance;
        ghost.x = dragOff ? x - ghost.width / 2 : iconX - ghost.width / 2;
        if (dragOff) return;
        const target = Math.floor((y - colY) / place);
        if (target >= 0 && target < dockModel.count && target !== dragRow) {
            dockModel.move(dragRow, target);
            // the model keeps pinned places together: find where the item really is now
            for (let i = 0; i < col.children.length; ++i) {
                const c = col.children[i];
                if (c.appId === dragId) { dragRow = c.index; break; }
            }
        }
    }
    function endDrag() {
        if (dumpPositions) console.info("macdock-drag end", dragId, dragRow, dragOff);
        if (dragOff && dragRow >= 0) {
            poof.x = ghost.x + ghost.width / 2 - poof.width / 2;
            poof.y = ghost.y + ghost.height / 2 - poof.height / 2;
            poof.run();
            dockModel.keepInDock(dragRow, false);
        }
        cancelDrag();
    }
    function cancelDrag() {
        dragId = "";
        dragRow = -1;
        dragOff = false;
    }
    // the puff where a removed icon was let go: a quick ring of soft dots that spreads and fades (no Apple art)
    Item {
        id: poof
        width: 48; height: 48
        visible: false
        opacity: 0
        scale: 0.6
        function run() { visible = true; poofAnim.restart(); }
        Repeater {
            model: 8
            Rectangle {
                required property int index
                width: 12; height: 12; radius: 6
                color: Qt.rgba(1, 1, 1, 0.85)
                x: 18 + 16 * Math.cos(index * Math.PI / 4)
                y: 18 + 16 * Math.sin(index * Math.PI / 4)
            }
        }
        SequentialAnimation {
            id: poofAnim
            ParallelAnimation {
                NumberAnimation { target: poof; property: "opacity"; from: 0.9; to: 0; duration: 320; easing.type: Easing.InQuad }
                NumberAnimation { target: poof; property: "scale"; from: 0.6; to: 1.4; duration: 320; easing.type: Easing.OutCubic }
            }
            ScriptAction { script: poof.visible = false }
        }
    }
    Image {
        id: ghost
        visible: root.dragId.length > 0
        opacity: root.dragOff ? 0.75 : 1
        width: root.iconSize
        height: width
        x: root.snap(root.iconX - width / 2)
        sourceSize: Qt.size(root.iconSource, root.iconSource)
        smooth: true
        mipmap: true
        z: 10
    }

    // ---- the Downloads stack's popup -------------------------------------------------------------------------
    property bool stackOpen: false
    onStackOpenChanged: {
        dockWindow.setFocusable(stackOpen);
        if (stackOpen) popup.forceActiveFocus();
        updateInput();
    }
    Connections {
        target: dockWindow
        function onActiveChanged() { if (!dockWindow.active) root.stackOpen = false; }
    }
    StackPopup {
        id: popup
        skin: root.skin
        open: root.stackOpen
        x: root.thickness + 3
        arrowY: root.colY + stackIcon.y + stackIcon.height / 2
        maxHeight: root.along - dockWindow.topInset - 16
        onCloseRequested: root.stackOpen = false
        onVisibleChanged: root.updateInput()
    }

    // ---- how far the window reaches away from the edge (DOCK3 2026-12-18) -------------------------------------
    // Qt Quick redraws, and KWin blends, the WHOLE surface on every Dock frame: at 609 px wide (room for the stack's
    // popup) a hover sweep cost 0.95 ms GPU and 19 % of a core per frame-second on the 2015, vs 0.22 ms and 10 % for
    // the slab alone (nested A/B, 570 frames each). So the window is as wide as the widest label any place can show
    // (names, notices: measured whether shown or not, so hovering never resizes it), and full width only while the
    // popup, a drag or the puff needs the room. Nothing drawn moves: the same items, in a window cut to their extent.
    readonly property real labelReach: {
        let r = 0;
        for (let i = 0; i < root.children.length; ++i) {
            const c = root.children[i];
            if (c.dockLabel === true && c.text.length > 0) r = Math.max(r, c.x + c.fullWidth);
        }
        return r;
    }
    readonly property bool needsRoom: stackOpen || popup.visible || dragId.length > 0 || poof.visible
    readonly property int reach: needsRoom ? 100000 : Math.ceil(Math.max(thickness, labelReach + 4))
    onReachChanged: dockWindow.setAcross(reach)
    onWidthChanged: updateInput()
    onHeightChanged: updateInput()

    // ---- where the Dock takes clicks ------------------------------------------------------------------------
    function updateInput() {
        const local = [Qt.rect(0, slab.y, root.thickness, slab.height)];
        if (popup.visible || stackOpen) local.push(Qt.rect(popup.x, popup.y, popup.width, popup.height));
        // through the edge transform into window coordinates
        dockWindow.setInputRects(local.map(r => root.mapToItem(null, r.x, r.y, r.width, r.height)));
    }
    Connections {
        target: slab
        function onYChanged() { root.updateInput(); }
        function onHeightChanged() { root.updateInput(); }
    }
    Component.onCompleted: { updateInput(); dockWindow.setAcross(reach); }
}
