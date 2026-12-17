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
    property real k: 1                    // size factor (1 = the bar; the fallback popup draws it larger)
    readonly property var g: Geo.G
    readonly property var lay: g.layout[mode] || g.layout.bat
    readonly property bool critical: percent <= g.colour.critical_at
    readonly property bool low: percent <= g.colour.low_at
    readonly property color line: critical ? g.colour.critical : low ? g.colour.low : g.colour.dim
    readonly property color fillColour: critical ? g.colour.critical : low ? g.colour.low : g.colour.fill
    readonly property color numberColour: critical ? g.colour.critical : low ? g.colour.low : g.colour.text
    readonly property real level: Math.max(0, Math.min(100, percent)) / 100

    implicitWidth: b.k * (lay.width)
    implicitHeight: b.k * 25

    Image {                                // bolt / plug, from the icon pack's 24-grid glyphs (half size)
        visible: !!b.lay.side
        source: b.lay.side ? Qt.resolvedUrl("../images/" + b.lay.side + ".svg") : ""
        x: b.k * (b.lay.side_x)
        y: b.k * (b.g.SIDE_TOP)
        width: b.k * (b.lay.side ? b.g.side[b.lay.side].w : 0)
        height: b.k * (b.lay.side ? b.g.side[b.lay.side].h : 0)
        sourceSize: Qt.size(Math.ceil(width), Math.ceil(height))
        smooth: true
    }
    Rectangle {                            // outline (QML draws the border inside: outer box = the drawing's box)
        x: b.k * (b.lay.body_x)
        y: b.k * (b.g.BAR_TOP)
        width: b.k * (b.g.W)
        height: b.k * (b.g.H)
        radius: b.k * (b.g.R + b.g.SW / 2)
        color: "transparent"
        border.width: b.k * (b.g.SW)
        border.color: b.line
        antialiasing: true
    }
    Rectangle {                            // nub
        x: b.k * (b.lay.body_x + b.g.W + b.g.NUB_GAP)
        y: b.k * (b.g.BAR_TOP + b.g.H / 2 - b.g.NUB_H / 2)
        width: b.k * (b.g.NUB_W)
        height: b.k * (b.g.NUB_H)
        radius: b.k * (b.g.NUB_R)
        color: b.line
        antialiasing: true
    }
    Rectangle {                            // level
        visible: b.level > 0
        x: b.k * (b.lay.body_x + b.g.SW + b.g.PAD)
        y: b.k * (b.g.BAR_TOP + b.g.SW + b.g.PAD)
        width: b.k * (Math.max((b.g.W - 2 * b.g.SW - 2 * b.g.PAD) * b.level, 1.2))
        height: b.k * (b.g.H - 2 * b.g.SW - 2 * b.g.PAD)
        radius: b.k * (b.g.FILL_R)
        color: b.fillColour
        antialiasing: true
    }
    FontMetrics { id: fm; font: num.font }
    Text {                                 // the number, centred on the body (optical shift toward the nub side)
        id: num
        text: b.percent
        color: b.numberColour
        font.family: "Ubuntu"
        font.pointSize: b.k * (b.g.FONT_PX * 0.75)  // 10.5 px (QFont pixel sizes are whole numbers)
        font.weight: Font.Medium
        renderType: Text.NativeRendering
        x: b.k * (b.lay.body_x + b.g.W / 2 + b.g.NUM_DX) - width / 2
        y: b.k * (b.g.BAR_TOP + b.g.NUM_BASE) - fm.ascent
    }
}
