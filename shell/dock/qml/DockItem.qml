// macdock — one app place on the Dock: the icon, its light, its label, clicks, drops, drag to reorder, and the
// way in and out (the place grows open / closes with the same curve, 280 ms OutCubic: the user's 2026-11-11 ask that
// closing an app look as good as opening one).
import QtQuick
import QtQuick.Effects
import QtQuick.Window

Item {
    id: item
    required property int index
    required property string appId
    required property string name
    required property string iconName
    required property bool pinned
    required property bool running
    required property bool active
    required property bool launching
    required property bool leaving
    required property string notice
    required property bool isLaunchpad

    property var dock          // Main.qml's root
    property real appear: 1    // 0 → 1 as the place opens, 1 → 0 as it closes
    readonly property bool dragged: dock.dragId === appId

    width: dock.thickness
    height: dock.place * appear
    // an app dragged in from elsewhere opens a gap before this place (Main.qml dropGap): slide one place along
    transform: Translate {
        y: item.dock.gapShift(item.index)
        Behavior on y { NumberAnimation { duration: 240; easing.type: Easing.OutCubic } }
    }
    z: hover.containsMouse ? 2 : 1

    Component.onCompleted: {
        if (dock.settled) { appear = 0; opening.start(); }
    }
    onLeavingChanged: {
        if (leaving) { opening.stop(); closing.start(); }
        else if (appear < 1) { closing.stop(); opening.start(); }
    }
    NumberAnimation { id: opening; target: item; property: "appear"; to: 1; duration: 280; easing.type: Easing.OutCubic }
    SequentialAnimation {
        id: closing
        NumberAnimation { target: item; property: "appear"; to: 0; duration: 280; easing.type: Easing.OutCubic }
        ScriptAction { script: dockModel.finishLeave(item.appId) }
    }

    Light {
        skin: item.dock.skin
        running: item.running
        launching: item.launching
        x: item.dock.lightX - width / 2
        anchors.verticalCenter: parent.verticalCenter
    }

    Image {
        id: icon
        source: "image://icon/" + encodeURIComponent(item.iconName)
        sourceSize: Qt.size(item.dock.iconSource, item.dock.iconSource)
        width: item.dock.iconSize
        height: width
        x: item.dock.snap(item.dock.iconX - width / 2)
        rotation: item.dock.upright
        transform: Scale { xScale: item.dock.mirrored ? -1 : 1; origin.x: icon.width / 2 }   // icon.: a bare "width" here is the place's (49 px), which pushed right-edge icons 17 px out
        // whole pixels on screen (the column itself is on whole pixels): sharp at rest, no block steps in motion
        y: item.dock.snap(item.y + (item.height - height) / 2) - item.y   // device pixels (BUGW5)
        smooth: true
        mipmap: true
        asynchronous: false
        // arriving and leaving icons grow / shrink with their place, so they never spill onto a neighbour
        opacity: item.dragged ? 0 : item.appear
        scale: 0.4 + 0.6 * item.appear
        layer.enabled: hover.pressed || drop.containsDrag
        layer.effect: MultiEffect { brightness: hover.pressed ? -0.35 : -0.18 }

        onXChanged: report.restart()
        onYChanged: report.restart()
    }
    // the minimise target for this app's windows (Genie flies to the icon): reported once the layout settles
    Timer {
        id: report
        interval: 300
        onTriggered: {
            const r = icon.mapToItem(null, 0, 0, icon.width, icon.height);   // through the edge transform
            dockModel.setIconRect(item.index, Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height));
            if (item.isLaunchpad) { // Launchpad's icons fly out of here (pack D4 B / D5): its centre on screen
                const ox = dockWindow.edge === "right" ? Screen.width - dockWindow.width : 0;
                const oy = Screen.height - dockWindow.height;
                shared.launchpadX = Math.round(ox + r.x + r.width / 2);
                shared.launchpadY = Math.round(oy + r.y + r.height / 2);
            }
        }
    }
    Connections {
        target: item.dock
        function onColYChanged() { report.restart(); }
    }

    MouseArea {
        id: hover
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        property point pressAt
        property bool moved: false
        onPressed: mouse => {
            pressAt = mapToItem(null, mouse.x, mouse.y);
            moved = false;
        }
        onPositionChanged: mouse => {
            if (!pressed || !(pressedButtons & Qt.LeftButton)) return;
            const p = mapToItem(null, mouse.x, mouse.y);
            if (!moved && Math.abs(p.y - pressAt.y) + Math.abs(p.x - pressAt.x) > 8 && item.pinned) {
                moved = true;
                item.dock.beginDrag(item.appId, item.iconName, item.index);
            }
            if (moved) item.dock.dragTo(p.x, p.y);
        }
        onReleased: mouse => {
            if (dumpPositions) console.info("macdock-release", item.appId, moved);
            if (moved) { item.dock.endDrag(); return; }
        }
        onCanceled: { if (dumpPositions) console.info("macdock-cancel", item.appId); if (moved) item.dock.cancelDrag(); }
        onClicked: mouse => {
            if (moved) return;
            if (mouse.button === Qt.RightButton) {
                const p = mapToItem(null, item.width, item.height / 2);
                dockModel.showMenu(item.index, Math.round(p.x), Math.round(p.y));
            } else {
                dockModel.activate(item.index);
            }
        }
    }

    DropArea {
        id: drop
        anchors.fill: parent
        // files dropped on the icon open with this app; an app dragged in (its .desktop file, from Kickoff, KRunner,
        // Spotlight, Dolphin) is kept in the Dock at the gap where it is let go instead (C6, user 2026-12-18).
        // On Wayland the URLs often arrive only with the drop (Qt: "Failed retrieving files, falling back to uris"),
        // so which of the two it is gets decided in onDropped; the gap marker shows when they are known earlier.
        property bool apps: false
        function gap(y) { return item.dock.gapAt(mapToItem(item.dock, 0, y).y); }
        onEntered: drag => {
            const urls = drag.urls.map(u => u.toString());
            if (dumpPositions) console.info("macdock-dropenter", item.appId, JSON.stringify(urls));
            apps = urls.length > 0 && dockModel.isApps(urls);
            drag.accepted = drag.hasUrls && (apps || urls.length === 0 || dockModel.canDrop(item.index));
            item.dock.dropGap = apps ? gap(drag.y) : -1;
        }
        onPositionChanged: drag => { if (apps) item.dock.dropGap = gap(drag.y); }
        onExited: item.dock.dropGap = -1
        onDropped: drop => {
            const urls = drop.urls.map(u => u.toString());
            item.dock.dropGap = -1;
            if (dumpPositions) console.info("macdock-drop", item.appId, JSON.stringify(urls));
            if (dockModel.isApps(urls)) {
                dockModel.addApps(urls, gap(drop.y));
            } else if (dockModel.canDrop(item.index)) {
                dockModel.launch(item.index, urls);
            } else {
                return;
            }
            drop.acceptProposedAction();
        }
    }

    Label {
        skin: item.dock.skin
        parent: item.dock
        text: item.notice.length > 0 ? item.notice : item.name
        iconName: item.notice.length > 0 ? "dialog-warning" : ""
        shown: (item.notice.length > 0 || (hover.containsMouse && !hover.pressed)) && !item.dock.dragId && !item.dock.stackOpen && !item.leaving
        x: item.dock.thickness + 4
        y: Math.round(item.dock.colY + item.y + item.height / 2 - height / 2)
    }
}
