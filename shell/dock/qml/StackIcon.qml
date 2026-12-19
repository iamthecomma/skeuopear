// macdock — the Downloads stack beside the Trash, as on the Mac: shown as a pile of the newest downloads ("Stack")
// or as the Downloads folder ("Folder"); click opens the stack's popup to its right.
import QtQuick
import QtQuick.Effects

Item {
    id: stack
    property var dock
    property string displayAs: "stack"
    signal toggled()
    width: dock.thickness
    height: dock.place
    readonly property bool asFolder: displayAs === "folder" || downloads.count === 0

    Item {
        id: pile
        width: stack.dock.iconSize
        height: width
        x: stack.dock.snap(stack.dock.iconX - width / 2)
        rotation: stack.dock.upright
        transform: Scale { xScale: stack.dock.mirrored ? -1 : 1; origin.x: pile.width / 2 }
        y: stack.dock.snap(stack.y + (stack.height - height) / 2) - stack.y   // device pixels (BUGW5)
        layer.enabled: mouse.pressed || stack.dock.stackOpen
        layer.effect: MultiEffect { brightness: mouse.pressed ? -0.35 : -0.15 }

        Image {
            visible: stack.asFolder
            anchors.fill: parent
            source: "image://icon/folder-download"
            sourceSize: Qt.size(stack.dock.iconSource, stack.dock.iconSource)
            smooth: true; mipmap: true
        }
        // up to three newest items, the newest on top, the ones below turned a little (the Mac's pile)
        Repeater {
            model: stack.asFolder ? 0 : Math.min(3, downloads.count)
            delegate: Item {
                id: card
                required property int index
                readonly property int rank: Math.min(3, downloads.count) - 1 - index   // draw the oldest first
                readonly property var entry: (downloads.revision, downloads.get(rank))
                anchors.fill: parent
                rotation: [0, -7, 6][rank]
                scale: [1, 0.94, 0.9][rank]
                y: [0, -1.5, -3][rank]
                z: 3 - rank
                Image {
                    anchors.fill: parent
                    visible: !card.entry.isImage
                    source: "image://icon/" + encodeURIComponent(card.entry.iconName || "unknown")
                    sourceSize: Qt.size(stack.dock.iconSource, stack.dock.iconSource)
                    smooth: true; mipmap: true
                }
                Rectangle { // a picture: its own thumbnail on a white print border, like the Mac's stack
                    visible: card.entry.isImage
                    anchors.centerIn: parent
                    width: thumb.paintedWidth + 3
                    height: thumb.paintedHeight + 3
                    color: "#f4f4f4"
                    border.color: Qt.rgba(0, 0, 0, 0.35)
                    border.width: 0.5
                    Image {
                        id: thumb
                        anchors.centerIn: parent
                        width: stack.dock.iconSize - 4
                        height: width
                        fillMode: Image.PreserveAspectFit
                        source: card.entry.isImage ? "image://thumb/" + encodeURIComponent(card.entry.path) : ""
                        sourceSize: Qt.size(stack.dock.iconSource, stack.dock.iconSource)
                        asynchronous: true
                        smooth: true
                    }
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
                const p = mapToItem(null, stack.width, stack.height / 2);
                downloads.showStackMenu(Math.round(p.x), Math.round(p.y));
            } else {
                stack.toggled();
            }
        }
    }
    Label {
        skin: stack.dock.skin
        parent: stack.dock
        text: downloads.title
        shown: mouse.containsMouse && !mouse.pressed && !stack.dock.stackOpen && !stack.dock.dragId
        x: stack.dock.thickness + 4
        y: Math.round(stack.dock.colY + stack.y + stack.height / 2 - height / 2)
    }
}
