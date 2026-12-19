// macdock — the Trash at the Dock's end: click opens it, files dropped on it go there, right click: Open / Empty Trash.
// The bin is the theme's own Trash (one meaning, one icon): the rattan (wicker) basket, drawing b, the theme's pick
// (generators/vendor/picks/drafts/icons/trash/b.svg + trash-full/b.svg; DECIDED "Dock Trash = wicker basket", SC1),
// copied into art/trash-{empty,full}.svg. The wire-mesh basket a (pack XI1, 2026-11-25) was dropped by that later pick
// and must not come back (user 2026-12-18, L7). A new pick there = copy the two files again.
import QtQuick
import QtQuick.Effects

Item {
    id: bin
    property var dock
    width: dock.thickness
    height: dock.place
    readonly property bool full: trash.count > 0

    Image {
        id: icon
        source: bin.full ? "qrc:/art/trash-full.svg" : "qrc:/art/trash-empty.svg"
        sourceSize: Qt.size(bin.dock.iconSource, bin.dock.iconSource)
        width: bin.dock.iconSize
        height: width
        x: bin.dock.snap(bin.dock.iconX - width / 2)
        rotation: bin.dock.upright
        transform: Scale { xScale: bin.dock.mirrored ? -1 : 1; origin.x: icon.width / 2 }
        y: bin.dock.snap(bin.y + (bin.height - height) / 2) - bin.y   // device pixels (BUGW5)
        smooth: true
        mipmap: true
        layer.enabled: mouse.pressed || drop.containsDrag
        layer.effect: MultiEffect { brightness: mouse.pressed ? -0.35 : -0.2 }

        // a slow delete (the helper publishes progress only after 2 s): a thin ring around the bin fills clockwise
        // from the top (pack D3 "lixo" a). Child of the icon, so it stays upright with it on every edge.
        Canvas {
            id: ring
            anchors.centerIn: parent
            width: parent.width + 8
            height: width
            opacity: deleter.active ? 1 : 0
            visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }
            property real shown: deleter.fraction
            Behavior on shown { NumberAnimation { duration: 300; easing.type: Easing.OutCubic } }
            onShownChanged: requestPaint()
            onVisibleChanged: requestPaint()
            onPaint: {
                const c = getContext("2d");
                c.reset();
                const r = width / 2 - 2, cx = width / 2, cy = height / 2;
                c.lineWidth = 2.5;
                c.lineCap = "round";
                c.strokeStyle = Qt.rgba(0, 0, 0, 0.45);          // the track
                c.beginPath(); c.arc(cx, cy, r, 0, 2 * Math.PI); c.stroke();
                c.strokeStyle = Qt.rgba(1, 1, 1, 0.10);          // its lit rim
                c.lineWidth = 1;
                c.beginPath(); c.arc(cx, cy, r + 1.5, 0, 2 * Math.PI); c.stroke();
                if (shown > 0.005) {
                    c.lineWidth = 2.5;
                    c.strokeStyle = bin.dock.skin.lightCore;
                    c.beginPath(); c.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * Math.min(1, shown)); c.stroke();
                }
            }
        }
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        onClicked: m => {
            if (m.button === Qt.RightButton) {
                const p = mapToItem(null, bin.width, bin.height / 2);
                trash.showTrashMenu(Math.round(p.x), Math.round(p.y));
            } else {
                trash.openFolder();
            }
        }
    }
    DropArea {
        id: drop
        anchors.fill: parent
        onEntered: d => { d.accepted = d.hasUrls; }
        onDropped: d => {
            const urls = d.urls.map(u => u.toString());
            if (!deleter.trash(urls)) trash.moveToTrash(urls);   // the background helper first (never blocks)
            d.acceptProposedAction();
        }
    }
    Label {
        skin: bin.dock.skin
        parent: bin.dock
        text: qsTr("Trash")
        shown: mouse.containsMouse && !mouse.pressed && !bin.dock.stackOpen && !bin.dock.dragId
        x: bin.dock.thickness + 4
        y: Math.round(bin.dock.colY + bin.y + bin.height / 2 - height / 2)
    }
}
