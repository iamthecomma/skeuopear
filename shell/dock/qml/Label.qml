// macdock — the name label beside a Dock icon (as the Mac's side Dock shows it), also used for notices
// ("Steam is running but has not opened a window"). Drawn in the Dock's own surface; takes no clicks.
import QtQuick
import QtQuick.Window

Item {
    id: label
    property var skin
    property string text
    property string iconName
    property bool shown: false
    property real arrowY: height / 2   // where the arrow points, in the label's coordinates
    readonly property bool dockLabel: true  // Main.qml sizes the window to the widest label (shown or not)
    // the width once shown, also while hidden (a hidden Row lays out nothing, so `width` is then too small)
    readonly property real fullWidth: arrow + 20 + Math.ceil(metrics.advanceWidth) + (iconName.length > 0 ? 22 : 0)
    TextMetrics { id: metrics; font.pixelSize: 13; text: label.text }

    readonly property int arrow: 6
    width: body.width + arrow
    height: 26
    // a plain animation, not an Animator: quick show/hide flips (hover, click, move on) left a render-thread
    // Animator stuck at ~10 % (seen in the nested test, 2026-11-25)
    opacity: shown && text.length > 0 ? 1 : 0
    visible: opacity > 0
    Behavior on opacity { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
    // edges (Main.qml turns the whole Dock): right = text mirrored back; bottom = the label turned upright and
    // moved so it sits centred above the icon, without the side arrow
    readonly property bool onBottom: dockWindow.edge === "bottom"
    rotation: onBottom ? 90 : 0
    transform: Translate { x: label.onBottom ? -(label.width - label.height) / 2 + 2 : 0 }

    Canvas { // the arrow, joined to the body without a seam
        visible: !label.onBottom
        id: tip
        x: 0
        y: Math.round(label.arrowY - 7)
        width: label.arrow + 1
        height: 14
        onPaint: {
            const c = getContext("2d");
            c.reset();
            c.fillStyle = label.skin.hudFill;
            c.beginPath();
            c.moveTo(width, 0);
            c.lineTo(0.5, 7);
            c.lineTo(width, 14);
            c.closePath();
            c.fill();
            c.strokeStyle = label.skin.hudEdge;
            c.lineWidth = 1;
            c.beginPath();
            c.moveTo(width, 0.5);
            c.lineTo(0.5, 7);
            c.lineTo(width, 13.5);
            c.stroke();
        }
    }
    Rectangle {
        id: body
        x: label.arrow
        height: label.height
        width: row.implicitWidth + 20
        radius: 6
        color: label.skin.hudFill
        border.color: label.skin.hudEdge
        border.width: 1
        Row {
            id: row
            anchors.centerIn: parent
            transform: Scale { xScale: dockWindow.edge === "right" ? -1 : 1; origin.x: row.width / 2 }
            spacing: 6
            Image {
                visible: label.iconName.length > 0
                source: visible ? "image://icon/" + label.iconName : ""
                // device size (28 px at 1.75): a 16 px raster stretched to 28 was soft (BUGW5)
                sourceSize: Qt.size(Math.round(16 * Screen.devicePixelRatio), Math.round(16 * Screen.devicePixelRatio))
                width: 16; height: 16
                anchors.verticalCenter: parent.verticalCenter
            }
            Text {
                text: label.text
                color: label.skin.hudText
                font.pixelSize: 13
                anchors.verticalCenter: parent.verticalCenter
                style: Text.Raised
                styleColor: Qt.rgba(0, 0, 0, 0.5)
            }
        }
    }
    // hide the arrow's inner stroke where it meets the body's border
    Rectangle {
        visible: !label.onBottom
        x: label.arrow; width: 1.5
        y: tip.y + 1.5; height: 11
        color: label.skin.hudFill
    }
}
