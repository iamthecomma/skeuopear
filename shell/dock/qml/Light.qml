// macdock — the light on the Dock's edge beside a running app. While the app starts it breathes (no bounce, the
// user's choice of 2026-11-10) and keeps breathing until the app's window is there, however long that takes
// (2026-11-25: Plasma's light gave up after a few seconds, so slow apps looked failed). The breathing runs on Qt's
// render thread (OpacityAnimator), so it stays smooth while the rest of the Dock is busy.
import QtQuick

Item {
    id: light
    property var skin
    property bool running: false
    property bool launching: false

    width: 13
    height: 13
    opacity: running ? 1 : 0

    Rectangle { // soft halo
        anchors.centerIn: parent
        width: 13; height: 13; radius: 6.5
        color: light.skin.lightGlow
        opacity: 0.16
    }
    Rectangle { // glow
        anchors.centerIn: parent
        width: 8; height: 8; radius: 4
        color: light.skin.lightGlow
        opacity: 0.55
    }
    Rectangle { // core
        anchors.centerIn: parent
        width: 4.5; height: 4.5; radius: 2.25
        color: light.skin.lightCore
    }

    // first up from wherever the light is (dark, or lit by an app already running), so it never jumps; then the
    // breathing proper. Explicit from/to: Animators in a group take their start value once, when the group starts,
    // so a bare "to" made the fall a jump (nested test 2026-11-25, frame capture)
    SequentialAnimation {
        id: breath
        OpacityAnimator { target: light; to: 1; duration: 800; easing.type: Easing.InOutSine }
        SequentialAnimation {
            loops: Animation.Infinite
            OpacityAnimator { target: light; from: 1; to: 0.18; duration: 800; easing.type: Easing.InOutSine }
            OpacityAnimator { target: light; from: 0.18; to: 1; duration: 800; easing.type: Easing.InOutSine }
        }
    }
    OpacityAnimator {
        id: settle
        target: light
        duration: 280
        easing.type: Easing.OutCubic
    }

    onLaunchingChanged: update()
    onRunningChanged: update()
    Component.onCompleted: if (launching) breath.start()

    function update() {
        if (launching) {
            settle.stop();
            if (!breath.running) breath.start();
            return;
        }
        breath.stop();
        settle.to = running ? 1 : 0;
        settle.from = light.opacity;
        settle.restart();
    }
}
