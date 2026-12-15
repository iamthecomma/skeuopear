// macdock — the Trash at the Dock's end: click opens it, files dropped on it go there, right click: Open / Empty Trash.
// The bin is the theme's own Trash (one meaning, one icon): aluminium-theme's wire-mesh basket, drawing a, which the user
// picked on 2026-11-25 (pack XI1) for the theme and the Dock alike — copied from aluminium-theme/drafts/icons/trash/a.svg
// and trash-full/a.svg into art/trash-{empty,full}.svg. A new pick there = copy the two files again.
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
        x: bin.dock.iconX - width / 2
        rotation: bin.dock.upright
        transform: Scale { xScale: bin.dock.mirrored ? -1 : 1; origin.x: width / 2 }
        y: Math.round(bin.y + (bin.height - height) / 2) - bin.y
        smooth: true
        mipmap: true
        layer.enabled: mouse.pressed || drop.containsDrag
        layer.effect: MultiEffect { brightness: mouse.pressed ? -0.35 : -0.2 }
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
            trash.moveToTrash(d.urls.map(u => u.toString()));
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
