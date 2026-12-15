// macdock — the Downloads stack opened: a dark panel to the stack's right with the newest downloads in a grid
// (the Mac's grid stack for a side Dock), an arrow pointing at the stack, and "Open in Files" at the bottom.
// Click an item to open it; the panel closes on a click elsewhere, Escape, or a second click on the stack.
import QtQuick

Item {
    id: pop
    property var skin
    property bool open: false
    property real arrowY: 0          // the stack icon's centre, in the Dock window
    property real maxHeight: 600
    signal closeRequested()

    readonly property int arrow: 9
    readonly property int cols: Math.max(1, Math.min(4, downloads.count))
    readonly property int cell: 96
    readonly property int header: 32
    readonly property int footer: 40
    readonly property int pad: 10
    readonly property int rows: Math.ceil(downloads.count / cols)
    readonly property real gridHeight: Math.min(rows * (cell + 4), maxHeight - header - footer - 2 * pad)
    readonly property real bodyHeight: header + Math.max(gridHeight, downloads.count ? 0 : 50) + footer + pad

    width: arrow + body.width
    height: bodyHeight
    // keep the panel on screen; the arrow keeps pointing at the stack
    y: Math.max(8, Math.min(arrowY - height / 2, (parent ? parent.height : 800) - height - 8))

    // opening: scale up from the arrow's tip (the family's popup motion, 250 ms OutBack); closing: quick fade
    transformOrigin: Item.Left
    opacity: open ? 1 : 0
    scale: open ? 1 : 0.9
    visible: opacity > 0
    Behavior on opacity { NumberAnimation { duration: pop.open ? 160 : 140; easing.type: Easing.OutCubic } }
    Behavior on scale {
        NumberAnimation {
            duration: pop.open ? 250 : 140
            easing.type: pop.open ? Easing.OutBack : Easing.OutCubic
            easing.overshoot: 1.2
        }
    }

    Canvas {
        id: tip
        x: 0
        y: Math.round(pop.arrowY - pop.y - 10)
        width: pop.arrow + 1
        height: 20
        onPaint: {
            const c = getContext("2d");
            c.reset();
            c.fillStyle = pop.skin.hudFill;
            c.beginPath(); c.moveTo(width, 0); c.lineTo(0.5, 10); c.lineTo(width, 20); c.closePath(); c.fill();
            c.strokeStyle = pop.skin.hudEdge; c.lineWidth = 1;
            c.beginPath(); c.moveTo(width, 0.5); c.lineTo(0.5, 10); c.lineTo(width, 19.5); c.stroke();
        }
    }
    Rectangle {
        id: body
        x: pop.arrow
        width: pop.cols * pop.cell + 2 * pop.pad
        height: pop.height
        radius: 10
        color: pop.skin.hudFill
        border.color: pop.skin.hudEdge
        border.width: 1

        Text {
            id: title
            x: pop.pad + 2
            height: pop.header
            verticalAlignment: Text.AlignVCenter
            text: downloads.title
            color: pop.skin.hudText
            font.pixelSize: 13
            font.bold: true
        }
        Rectangle { x: 1; width: parent.width - 2; y: pop.header - 1; height: 1; color: Qt.rgba(1, 1, 1, 0.08) }

        Text {
            visible: downloads.count === 0
            anchors.horizontalCenter: parent.horizontalCenter
            y: pop.header + 16
            text: qsTr("No downloads")
            color: pop.skin.hudSubText
            font.pixelSize: 13
        }

        GridView {
            id: grid
            x: pop.pad
            y: pop.header + 4
            width: pop.cols * pop.cell
            height: pop.gridHeight
            cellWidth: pop.cell
            cellHeight: pop.cell + 4
            clip: true
            interactive: contentHeight > height
            boundsBehavior: Flickable.StopAtBounds
            model: downloads
            delegate: Item {
                id: cellItem
                required property int index
                required property string name
                required property string path
                required property string iconName
                required property bool isImage
                width: pop.cell
                height: pop.cell + 4
                Rectangle {
                    anchors.fill: parent
                    anchors.margins: 2
                    radius: 6
                    color: pop.skin.hudHover
                    visible: cellMouse.containsMouse
                }
                Image {
                    id: cellIcon
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: 6
                    width: 52; height: 52
                    fillMode: Image.PreserveAspectFit
                    source: cellItem.isImage ? "image://thumb/" + encodeURIComponent(cellItem.path)
                                             : "image://icon/" + encodeURIComponent(cellItem.iconName || "unknown")
                    sourceSize: Qt.size(104, 104)
                    asynchronous: cellItem.isImage
                    smooth: true; mipmap: true
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: 62
                    width: pop.cell - 8
                    horizontalAlignment: Text.AlignHCenter
                    text: cellItem.name
                    color: pop.skin.hudText
                    font.pixelSize: 11
                    wrapMode: Text.Wrap
                    maximumLineCount: 2
                    elide: Text.ElideMiddle
                    style: Text.Raised
                    styleColor: Qt.rgba(0, 0, 0, 0.6)
                }
                MouseArea {
                    id: cellMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: { downloads.open(cellItem.index); pop.closeRequested(); }
                }
            }
        }

        Rectangle { x: 1; width: parent.width - 2; y: parent.height - pop.footer; height: 1; color: Qt.rgba(1, 1, 1, 0.08) }
        Rectangle { // "Open in Files ›": the Finder button of the Mac's stack
            id: openButton
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height - pop.footer + 8
            height: 24
            width: openText.implicitWidth + 24
            radius: 12
            color: openMouse.pressed ? Qt.rgba(1, 1, 1, 0.22) : (openMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.16) : Qt.rgba(1, 1, 1, 0.10))
            border.color: Qt.rgba(1, 1, 1, 0.18)
            Text {
                id: openText
                anchors.centerIn: parent
                text: qsTr("Open in Files") + "  ›"
                color: pop.skin.hudText
                font.pixelSize: 12
            }
            MouseArea {
                id: openMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: { downloads.openFolder(); pop.closeRequested(); }
            }
        }
    }
    Rectangle { // join the arrow to the body without the border line between them
        x: pop.arrow; width: 1.5
        y: tip.y + 1.5; height: 17
        color: pop.skin.hudFill
    }

    Keys.onEscapePressed: pop.closeRequested()
}
