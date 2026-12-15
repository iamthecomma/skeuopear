pragma Singleton
import QtQuick

// QML/Qt Quick side of the shared animation standard.
//
// Canonical copy: Project Archive/_shared/animations/qml/Motion.qml — see
// ANIMATIONS.md in the same folder for the full writeup. This is the QML
// counterpart to qt_widgets/motion.py (Qt Widgets apps use that instead;
// GrandmasVault is the only Qt Quick app so far and should import this
// rather than keep its own duration/easing constants on Theme.qml).
//
// GrandmasVault's Theme.qml currently defines duration: 180 / OutCubic for
// its own small-scale hover animations (SidebarItem.qml), which is a
// different value from the family standard below — flagged in
// ANIMATIONS.md rather than changed here, since it's a real inconsistency
// worth a deliberate decision, not a silent overwrite.
QtObject {
    // Scale-in (dialogs & alerts): grow from ~70% to 100%, centred, slight
    // overshoot. Qt Widgets' version uses QEasingCurve.OutBack; QML's
    // nearest built-in equivalent is Easing.OutBack too.
    readonly property int scaleInDuration: 250
    readonly property real scaleInStartFraction: 0.7
    readonly property int scaleInEasing: Easing.OutBack

    // Grow-from-anchor (opens where you clicked): top edge pinned, only
    // right/bottom edges travel.
    readonly property int growDuration: 280
    readonly property int growEasing: Easing.OutCubic

    // Sweep (next/back navigation between same-size pages/panels).
    readonly property int sweepDuration: 240
    readonly property int sweepEasing: Easing.OutCubic

    // Small-scale UI feedback (hover/selection color, not page-level
    // motion) — this is the family's default for a Behavior on a color or
    // opacity change that isn't one of the four shapes above.
    readonly property int microDuration: 180
    readonly property int microEasing: Easing.OutCubic
}
