// macdock — the Dock's look per global theme. Both skins are drawn in code (no Apple art), so either can ship.
// mountainlion: the 10.8 side Dock (smoked glass, bright edge line, blue-white light).
// pearluminium: dark graphite aluminium (brushed slab, softer edge, cool white light).
import QtQuick

QtObject {
    property string name: "mountainlion"
    readonly property bool pear: name === "pearluminium"

    // the slab
    readonly property color slabTop: pear ? Qt.rgba(0.20, 0.205, 0.215, 0.94) : Qt.rgba(0.14, 0.135, 0.155, 0.80)
    readonly property color slabMid: pear ? Qt.rgba(0.235, 0.24, 0.25, 0.94) : Qt.rgba(0.19, 0.185, 0.205, 0.80)
    readonly property color slabBottom: pear ? Qt.rgba(0.17, 0.175, 0.185, 0.94) : Qt.rgba(0.12, 0.115, 0.13, 0.80)
    readonly property color edge: pear ? Qt.rgba(1, 1, 1, 0.22) : Qt.rgba(1, 1, 1, 0.55)
    readonly property color innerEdge: pear ? Qt.rgba(1, 1, 1, 0.06) : Qt.rgba(1, 1, 1, 0.10)
    readonly property color outerShadow: Qt.rgba(0, 0, 0, pear ? 0.45 : 0.35)
    readonly property int radius: pear ? 9 : 8
    readonly property bool brushed: pear

    // the divider before Downloads and the Trash: an engraved line
    readonly property color dividerLight: Qt.rgba(1, 1, 1, pear ? 0.16 : 0.32)
    readonly property color dividerDark: Qt.rgba(0, 0, 0, pear ? 0.45 : 0.35)

    // the running light
    readonly property color lightCore: pear ? "#f4f8ff" : "#eaf4ff"
    readonly property color lightGlow: pear ? "#9fb8d8" : "#5aa8ff"

    // labels, notices and the Downloads stack
    readonly property color hudFill: Qt.rgba(0.08, 0.08, 0.09, 0.94)   // no blur behind it: nearly opaque, so windows below stay quiet
    readonly property color hudEdge: Qt.rgba(1, 1, 1, pear ? 0.18 : 0.28)
    readonly property color hudText: "#f2f2f2"
    readonly property color hudSubText: Qt.rgba(1, 1, 1, 0.62)
    readonly property color hudHover: Qt.rgba(1, 1, 1, 0.14)
    readonly property color hudAccent: "#3d8ef7"
}
