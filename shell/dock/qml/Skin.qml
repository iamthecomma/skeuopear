// macdock — the Dock's look. Two skins are drawn in code (no pictures), so both ship:
// skeuopear: smoked glass (DECIDED Dock material B): a dark see-through slab, bright edge line, blue-white light. Default.
// pearluminium: dark graphite aluminium (brushed slab, softer edge, cool white light).
// A skin folder installed from elsewhere (src/skinoverlay.h) starts from one of them and may change any colour or the
// radius: skinOverlay {name, base, colors, numbers}, set by main.cpp.
import QtQuick

QtObject {
    property string name: "skeuopear"
    readonly property bool pear: name === "pearluminium"
    readonly property var overlay: typeof skinOverlay !== "undefined" ? skinOverlay : ({})
    function pickColor(key: string, pearValue: color, glassValue: color): color {
        const c = overlay.colors ? overlay.colors[key] : undefined;
        return c !== undefined ? c : (pear ? pearValue : glassValue);
    }
    function pickNumber(key: string, pearValue: real, glassValue: real): real {
        const n = overlay.numbers ? overlay.numbers[key] : undefined;
        return n !== undefined ? n : (pear ? pearValue : glassValue);
    }

    // the slab
    readonly property color slabTop: pickColor("slabTop", Qt.rgba(0.20, 0.205, 0.215, 0.94), Qt.rgba(0.14, 0.135, 0.155, 0.80))
    readonly property color slabMid: pickColor("slabMid", Qt.rgba(0.235, 0.24, 0.25, 0.94), Qt.rgba(0.19, 0.185, 0.205, 0.80))
    readonly property color slabBottom: pickColor("slabBottom", Qt.rgba(0.17, 0.175, 0.185, 0.94), Qt.rgba(0.12, 0.115, 0.13, 0.80))
    readonly property color edge: pickColor("edge", Qt.rgba(1, 1, 1, 0.22), Qt.rgba(1, 1, 1, 0.55))
    readonly property color innerEdge: pickColor("innerEdge", Qt.rgba(1, 1, 1, 0.06), Qt.rgba(1, 1, 1, 0.10))
    readonly property color outerShadow: pickColor("outerShadow", Qt.rgba(0, 0, 0, 0.45), Qt.rgba(0, 0, 0, 0.35))
    readonly property int radius: pickNumber("radius", 9, 8)
    readonly property bool brushed: pear

    // the divider before Downloads and the Trash: an engraved line
    readonly property color dividerLight: pickColor("dividerLight", Qt.rgba(1, 1, 1, 0.16), Qt.rgba(1, 1, 1, 0.32))
    readonly property color dividerDark: pickColor("dividerDark", Qt.rgba(0, 0, 0, 0.45), Qt.rgba(0, 0, 0, 0.35))

    // the running light
    readonly property color lightCore: pickColor("lightCore", "#f4f8ff", "#eaf4ff")
    readonly property color lightGlow: pickColor("lightGlow", "#9fb8d8", "#5aa8ff")

    // labels, notices and the Downloads stack
    readonly property color hudFill: pickColor("hudFill", Qt.rgba(0.08, 0.08, 0.09, 0.94), Qt.rgba(0.08, 0.08, 0.09, 0.94))   // no blur behind it: nearly opaque
    readonly property color hudEdge: pickColor("hudEdge", Qt.rgba(1, 1, 1, 0.18), Qt.rgba(1, 1, 1, 0.28))
    readonly property color hudText: pickColor("hudText", "#f2f2f2", "#f2f2f2")
    readonly property color hudSubText: pickColor("hudSubText", Qt.rgba(1, 1, 1, 0.62), Qt.rgba(1, 1, 1, 0.62))
    readonly property color hudHover: pickColor("hudHover", Qt.rgba(1, 1, 1, 0.14), Qt.rgba(1, 1, 1, 0.14))
    readonly property color hudAccent: pickColor("hudAccent", "#3d8ef7", "#3d8ef7")
}
