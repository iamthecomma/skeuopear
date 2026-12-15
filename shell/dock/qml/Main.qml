// macdock — the Dock: a slab on the left edge, centred in the space under the menu bar, holding the app places,
// an engraved divider, the Downloads stack and the Trash. Everything to the slab's right (labels, the stack's
// popup) is drawn in the same window, which never resizes; clicks pass through wherever nothing is drawn.
import QtQuick
import QtQuick.Window

Item {
    id: root
    width: 600
    height: 800

    property Skin skin: Skin { name: skinName }

    // sizes (the Plasma Dock's, measured 2026-11-25: 49 px thick, a 6 px lane for the light, 8 px at both ends)
    readonly property int thickness: dockWindow.thickness
    readonly property int slabWidth: thickness - 1
    readonly property int lane: 6
    readonly property real lightX: 3
    readonly property real iconX: lane + (slabWidth - lane) / 2
    readonly property int ends: 8
    readonly property int margin: 9              // between the slab and the menu bar / the screen's bottom
    readonly property int fullPlace: 44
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
    readonly property real room: height - dockWindow.topInset - 2 * margin - 2 * ends - dividerHeight
    // continuous, so a crowded Dock re-fits in one smooth motion; each icon snaps its own position to whole pixels
    // (DockItem), so they stay sharp without the column stepping as a block
    readonly property real place: Math.max(20, Math.min(fullPlace, room / Math.max(1, places)))
    readonly property real iconSize: { const s = Math.round(place * 0.727); return s % 2 ? s + 1 : s; }
    readonly property int iconSource: 64          // rasterised once; scaled on the GPU while the Dock resizes

    // the column of places, centred in the free height (grows and shrinks from its centre, like the Mac's side Dock)
    readonly property real colHeight: col.height
    readonly property real slabHeight: colHeight + 2 * ends
    readonly property real colY: Math.round(Math.max(dockWindow.topInset + margin + ends,
                                          dockWindow.topInset + (height - dockWindow.topInset - slabHeight) / 2 + ends))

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
            if (id) console.info("macdock-pos", id, Math.round(root.iconX), Math.round(Screen.height - root.height + root.colY + c.y + c.height / 2));
        }
    }
    onColHeightChanged: dumpTimer.restart()
    Connections {
        target: dockModel
        function onRowsMoved() { dumpTimer.restart(); }
    }
    Timer { id: dumpTimer; interval: 600; onTriggered: root.dumpPlaces() }

    // ---- the slab --------------------------------------------------------------------------------------------
    Rectangle { // outer shadow: a 1 px dark line just outside the edge, so the slab stands off light wallpapers
        x: -root.skin.radius
        y: slab.y - 1
        width: root.slabWidth + root.skin.radius + 1
        height: slab.height + 2
        radius: root.skin.radius + 1
        color: "transparent"
        border.color: root.skin.outerShadow
        border.width: 1
    }
    Rectangle {
        id: slab
        x: -root.skin.radius
        y: root.colY - root.ends
        width: root.slabWidth + root.skin.radius
        height: root.slabHeight
        radius: root.skin.radius
        border.color: root.skin.edge
        border.width: 1
        gradient: Gradient {
            GradientStop { position: 0; color: root.skin.slabTop }
            GradientStop { position: 0.5; color: root.skin.slabMid }
            GradientStop { position: 1; color: root.skin.slabBottom }
        }
        Rectangle { // the inner light line, one pixel inside the edge (the 10.8 glass rim)
            anchors.fill: parent
            anchors.margins: 1
            radius: root.skin.radius - 1
            color: "transparent"
            border.color: root.skin.innerEdge
            border.width: 1
        }
        Image { // Pearluminium: faint brushed grain along the slab
            visible: root.skin.brushed
            anchors.fill: parent
            anchors.margins: 2
            source: root.skin.brushed ? "qrc:/art/brushed.png" : ""
            fillMode: Image.Tile
            opacity: 0.35
        }
    }

    // ---- the places ------------------------------------------------------------------------------------------
    Column {
        id: col
        x: 0
        y: root.colY
        Repeater {
            model: dockModel
            delegate: DockItem { dock: root }
        }
        Item { // the divider: an engraved line across the slab
            width: root.thickness
            height: root.dividerHeight
            Rectangle { x: 9; width: root.slabWidth - 18; y: 6; height: 1; color: root.skin.dividerDark }
            Rectangle { x: 9; width: root.slabWidth - 18; y: 7; height: 1; color: root.skin.dividerLight }
        }
        StackIcon {
            id: stackIcon
            dock: root
            displayAs: downloads.displayAs
            onToggled: root.stackOpen = !root.stackOpen
        }
        TrashIcon { dock: root }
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
        x: root.iconX - width / 2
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
        maxHeight: root.height - dockWindow.topInset - 16
        onCloseRequested: root.stackOpen = false
        onVisibleChanged: root.updateInput()
    }

    // ---- where the Dock takes clicks ------------------------------------------------------------------------
    function updateInput() {
        const rects = [Qt.rect(0, slab.y, root.thickness, slab.height)];
        if (popup.visible || stackOpen) rects.push(Qt.rect(popup.x, popup.y, popup.width, popup.height));
        dockWindow.setInputRects(rects);
    }
    Connections {
        target: slab
        function onYChanged() { root.updateInput(); }
        function onHeightChanged() { root.updateInput(); }
    }
    Component.onCompleted: updateInput()
}
