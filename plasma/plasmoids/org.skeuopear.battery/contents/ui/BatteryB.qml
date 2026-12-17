// The top-bar battery "B" (user pack R3-2, 2026-12-17): the number inside a wider battery, the level fills behind it,
// a bolt (charging) or plug (on AC) to its left; amber/red at the low/critical step. Every size, position and colour
// comes from geometry.js, which the image build GENERATES from the icon pack's battery drawing
// (generators/theme/parts/_battery.py); the bolt/plug SVGs come from the same code. Nothing is drawn from numbers here.
import QtQuick
import "geometry.js" as Geo

Item {
    id: b
    property int percent: 0
    property string mode: "bat"           // bat · chg · ac
    readonly property var G: Geo.G
    readonly property var L: G.layout[mode] || G.layout.bat
    readonly property bool critical: percent <= G.colour.critical_at
    readonly property bool low: percent <= G.colour.low_at
    readonly property color line: critical ? G.colour.critical : low ? G.colour.low : G.colour.dim
    readonly property color fillColour: critical ? G.colour.critical : low ? G.colour.low : G.colour.fill
    readonly property color numberColour: critical ? G.colour.critical : low ? G.colour.low : G.colour.text
    readonly property real level: Math.max(0, Math.min(100, percent)) / 100

    implicitWidth: L.width
    implicitHeight: 25

    Image {                                // bolt / plug, from the icon pack's 24-grid glyphs (half size)
        visible: !!b.L.side
        source: b.L.side ? Qt.resolvedUrl("../images/" + b.L.side + ".svg") : ""
        x: b.L.side_x
        y: b.G.SIDE_TOP
        width: b.L.side ? b.G.side[b.L.side].w : 0
        height: b.L.side ? b.G.side[b.L.side].h : 0
        sourceSize: Qt.size(Math.ceil(width), Math.ceil(height))
        smooth: true
    }
    Rectangle {                            // outline (QML draws the border inside: outer box = the drawing's box)
        x: b.L.body_x
        y: b.G.BAR_TOP
        width: b.G.W
        height: b.G.H
        radius: b.G.R + b.G.SW / 2
        color: "transparent"
        border.width: b.G.SW
        border.color: b.line
        antialiasing: true
    }
    Rectangle {                            // nub
        x: b.L.body_x + b.G.W + b.G.NUB_GAP
        y: b.G.BAR_TOP + b.G.H / 2 - b.G.NUB_H / 2
        width: b.G.NUB_W
        height: b.G.NUB_H
        radius: b.G.NUB_R
        color: b.line
        antialiasing: true
    }
    Rectangle {                            // level
        visible: b.level > 0
        x: b.L.body_x + b.G.SW + b.G.PAD
        y: b.G.BAR_TOP + b.G.SW + b.G.PAD
        width: Math.max((b.G.W - 2 * b.G.SW - 2 * b.G.PAD) * b.level, 1.2)
        height: b.G.H - 2 * b.G.SW - 2 * b.G.PAD
        radius: b.G.FILL_R
        color: b.fillColour
        antialiasing: true
    }
    FontMetrics { id: fm; font: num.font }
    Text {                                 // the number, centred on the body (optical shift toward the nub side)
        id: num
        text: b.percent
        color: b.numberColour
        font.family: "Ubuntu"
        font.pointSize: b.G.FONT_PX * 0.75  // 10.5 px (QFont pixel sizes are whole numbers)
        font.weight: Font.Medium
        renderType: Text.NativeRendering
        x: b.L.body_x + b.G.W / 2 + b.G.NUM_DX - width / 2
        y: b.G.BAR_TOP + b.G.NUM_BASE - fm.ascent
    }
}
