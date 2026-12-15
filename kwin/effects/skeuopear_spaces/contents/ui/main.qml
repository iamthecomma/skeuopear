/*
    Skeuopear Spaces gestures (started in the R1G motion lab) — QML scene effect, no C++.
    SPDX-License-Identifier: GPL-3.0-or-later

    Desktops follow a horizontal swipe through KWin's public SwipeGestureHandler (progress 0..1 per 200 px
    of finger travel, one direction per handler), finish by OUR rule: projected position (offset + velocity
    x 0.18 s) past half a desktop = switch, even when KWin calls the gesture "cancelled" (it activates only
    at progress 1). A PinchGestureHandler (thumb + 3 = 4 fingers, contracting) drives a Launchpad stand-in.
    Every handler event is logged with a timestamp ("skeuopear_spaces:") for the lab's numbers.
*/
import QtQuick
import org.kde.kwin as KWinComponents

KWinComponents.SceneEffect {
    id: effect

    property real offset: 0          // in desktops, + = towards the right-hand desktop
    property real velocity: 0        // desktops per second
    property real lastP: 0
    property double lastT: 0
    property int fromIndex: 0
    property real pinch: 0           // Launchpad stand-in, 0..1
    property bool settling: false

    function idx() { return KWinComponents.Workspace.desktops.indexOf(KWinComponents.Workspace.currentDesktop); }
    function log(s) { console.log("skeuopear_spaces: " + Date.now() + " " + s); }

    function track(sign, p, src) {
        const now = Date.now();
        if (!visible) { fromIndex = idx(); visible = true; settling = false; lastT = now; lastP = 0; velocity = 0; }
        const o = sign * p;
        if (lastT > 0 && now > lastT) velocity = 0.6 * velocity + 0.4 * (o - lastP) * 1000 / (now - lastT);
        lastP = o; lastT = now; offset = o;
        log(src + " progress=" + p.toFixed(3) + " v=" + velocity.toFixed(2));
    }
    function finish(kwinSays) {
        const projected = offset + velocity * 0.18;
        const n = KWinComponents.Workspace.desktops.length;
        let target = fromIndex;
        if (projected > 0.5 && fromIndex < n - 1) target = fromIndex + 1;
        if (projected < -0.5 && fromIndex > 0) target = fromIndex - 1;
        log("finish kwin=" + kwinSays + " offset=" + offset.toFixed(3) + " v=" + velocity.toFixed(2) + " -> desktop " + target);
        settle.from = offset; settle.to = target - fromIndex;
        settle.duration = Math.max(120, Math.min(380, 1000 * Math.abs(settle.to - offset) / Math.max(2.5, Math.abs(velocity))));
        settling = true; settle.restart();
        if (target !== fromIndex) KWinComponents.Workspace.currentDesktop = KWinComponents.Workspace.desktops[target];
    }

    NumberAnimation {
        id: settle; target: effect; property: "offset"; easing.type: Easing.OutCubic
        onFinished: { effect.visible = false; effect.offset = 0; effect.settling = false; effect.log("settled"); }
    }

    // swipe: touchpad (the user's Macs) and touchscreen (the lab drives this one with fake touch)
    KWinComponents.SwipeGestureHandler {
        direction: KWinComponents.SwipeGestureHandler.Left; fingerCount: 3
        deviceType: KWinComponents.SwipeGestureHandler.Touchpad
        onProgressChanged: effect.track(1, progress, "tp3-left")
        onActivated: effect.finish("activated"); onCancelled: effect.finish("cancelled")
    }
    KWinComponents.SwipeGestureHandler {
        direction: KWinComponents.SwipeGestureHandler.Right; fingerCount: 3
        deviceType: KWinComponents.SwipeGestureHandler.Touchpad
        onProgressChanged: effect.track(-1, progress, "tp3-right")
        onActivated: effect.finish("activated"); onCancelled: effect.finish("cancelled")
    }
    KWinComponents.SwipeGestureHandler {
        direction: KWinComponents.SwipeGestureHandler.Left; fingerCount: 3
        deviceType: KWinComponents.SwipeGestureHandler.Touchscreen
        onProgressChanged: effect.track(1, progress, "ts3-left")
        onActivated: effect.finish("activated"); onCancelled: effect.finish("cancelled")
    }
    KWinComponents.SwipeGestureHandler {
        direction: KWinComponents.SwipeGestureHandler.Right; fingerCount: 3
        deviceType: KWinComponents.SwipeGestureHandler.Touchscreen
        onProgressChanged: effect.track(-1, progress, "ts3-right")
        onActivated: effect.finish("activated"); onCancelled: effect.finish("cancelled")
    }
    KWinComponents.PinchGestureHandler {
        direction: KWinComponents.PinchGestureHandler.Contracting; fingerCount: 4
        onProgressChanged: { effect.pinch = Math.min(1, progress); effect.visible = true; effect.log("pinch progress=" + progress.toFixed(3)); }
        onActivated: { effect.log("pinch activated"); effect.visible = false; effect.pinch = 0; }
        onCancelled: { effect.log("pinch cancelled"); effect.visible = false; effect.pinch = 0; }
    }

    Component.onCompleted: log("loaded; desktops=" + KWinComponents.Workspace.desktops.length)

    delegate: Item {
        id: screen
        Rectangle { anchors.fill: parent; color: "#0d0e10" }
        Row {
            x: -(effect.fromIndex + effect.offset) * screen.width
            Repeater {
                model: KWinComponents.Workspace.desktops.length
                Rectangle {
                    width: screen.width; height: screen.height
                    color: Qt.hsla(0.58 + index * 0.13, 0.35, 0.22, 1)
                    border.color: "#000"; border.width: 2
                    Text { anchors.centerIn: parent; text: "Desktop " + (index + 1); color: "#e8e8e8"; font.pixelSize: 48; font.bold: true }
                }
            }
        }
        Rectangle { // Launchpad stand-in: fades/zooms in with the pinch
            anchors.fill: parent; color: "#202227"; opacity: effect.pinch * 0.92; visible: effect.pinch > 0
            scale: 1.15 - 0.15 * effect.pinch
            Text { anchors.centerIn: parent; text: "Launchpad " + Math.round(effect.pinch * 100) + " %"; color: "#fff"; font.pixelSize: 40 }
        }
        Text {
            anchors { left: parent.left; bottom: parent.bottom; margins: 16 }
            color: "#ffd860"; font.pixelSize: 18; font.family: "monospace"
            text: "offset " + effect.offset.toFixed(3) + "  v " + effect.velocity.toFixed(2) + " desk/s" + (effect.settling ? "  settling" : "")
        }
    }
}
