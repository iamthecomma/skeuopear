/*
    One Launchpad icon (fedora-mac-desktop, launchpad/): an app's icon, or a folder (dark glass
    square with up to nine of its apps in miniature), its name underneath; jiggles while
    arranging, with the close box on apps.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

pragma ComponentBehavior: Bound

import QtQuick

import org.kde.kirigami as Kirigami

Item {
    id: art

    required property var window
    // plain strings, so re-evaluating a tile's bindings (every rearrangement) changes nothing
    // here unless the tile really changed: a new icon source means a new texture upload
    property bool isFolder: false
    property string appId: ""               // an app
    property string folderName: ""          // a folder: its name and its apps, "\n"-joined
    property string folderItems: ""
    property bool jiggle: false
    property bool mergeHighlight: false     // an app is held over this one: about to make a folder
    property bool closeBox: false
    property bool selected: false           // first search result: Return opens it
    property bool hideLabel: false

    // the jiggle's pace (a quarter of its period, ms) and whether it is running (it starts a moment after `jiggle`)
    readonly property int quarter: 52 + Math.round(Math.random() * 16)
    property bool jiggling: false

    readonly property var app: appId ? window.launchpad.appById[appId] || null : null
    readonly property int iconSize: window.iconSize

    width: window.cellW
    height: window.cellH

    Item {
        id: iconBox
        x: Math.round((art.width - art.iconSize) / 2)
        y: window.iconTop
        width: art.iconSize
        height: art.iconSize

        // the folder forming under a held app, and the search highlight
        Rectangle {
            anchors.centerIn: parent
            width: parent.width + 12
            height: parent.height + 12
            radius: art.window.table && !art.isFolder ? width / 2 : Math.round(width * 0.22)
            color: Qt.rgba(0, 0, 0, 0.4)
            border.color: Qt.rgba(1, 1, 1, 0.25)
            opacity: art.mergeHighlight || art.selected ? 1 : 0
            scale: art.mergeHighlight ? 1.08 : 1
            Behavior on opacity { OpacityAnimator { duration: Motion.microDuration } }
            Behavior on scale { ScaleAnimator { duration: Motion.microDuration } }
        }

        // Pearluminium's table: every app rides on its own round chip, coloured from its icon, the icon fitted inside
        // (ChipProvider draws chip, shadows and icon as one picture, once per app, in a loader thread; every page's
        // tiles exist from the start, so they are all ready before Launchpad first opens)
        Image {
            visible: art.window.table && !art.isFolder
            width: Math.round(art.iconSize * 1.56)
            height: width
            x: Math.round((art.iconSize - width) / 2)
            y: x
            source: visible && art.app ? "image://chip/" + encodeURIComponent(art.app.icon) : ""
            sourceSize: Qt.size(Math.round(width * Screen.devicePixelRatio), Math.round(width * Screen.devicePixelRatio))
            asynchronous: true
            cache: true
            smooth: true
            scale: art.mergeHighlight ? 0.82 : 1
            Behavior on scale { ScaleAnimator { duration: Motion.microDuration; easing.type: Motion.microEasing } }
        }

        Image { // through the Dock's icon provider: rule G sizes Launchpad icons exactly like the Dock's (pack D5)
            anchors.fill: parent
            visible: !art.isFolder && !art.window.table
            source: art.app && visible ? "image://icon/" + encodeURIComponent(art.app.icon) : ""
            sourceSize: Qt.size(Math.round(width * Screen.devicePixelRatio), Math.round(width * Screen.devicePixelRatio))
            asynchronous: true
            smooth: true
            scale: art.mergeHighlight ? 0.78 : 1
            Behavior on scale { ScaleAnimator { duration: Motion.microDuration; easing.type: Motion.microEasing } }
        }

        // a folder: dark glass with its first nine apps (made only for folders)
        Loader {
            anchors.fill: parent
            active: art.isFolder
            sourceComponent: folderArt
        }
        Component {
            id: folderArt
        Rectangle {
            radius: Math.round(width * 0.2)
            color: Qt.rgba(0, 0, 0, 0.38)
            border.color: Qt.rgba(1, 1, 1, 0.22)

            Grid {
                anchors.centerIn: parent
                columns: 3
                spacing: Math.round(art.iconSize * 0.05)
                Repeater {
                    model: art.isFolder ? art.folderItems.split("\n").slice(0, 9) : []
                    delegate: Kirigami.Icon {
                        required property var modelData
                        width: Math.round(art.iconSize * 0.25)
                        height: width
                        source: art.window.launchpad.appById[modelData] ? art.window.launchpad.appById[modelData].icon : ""
                        animated: false
                    }
                }
            }
        }
        }

        // the close box pops in with the jiggle and pops out when arranging ends (a short zoom, a touch of overshoot);
        // not drawn at all (opacity 0) while it is away
        Item {
            id: closeImage
            width: 26
            height: 26
            x: -9
            y: -9
            opacity: art.closeBox ? 1 : 0
            scale: art.closeBox ? 1 : 0.3
            Behavior on opacity { OpacityAnimator { duration: 140 } }
            Behavior on scale { ScaleAnimator { duration: 200; easing.type: Easing.OutBack; easing.overshoot: 2 } }
            // Mountain Lion: the Dock's own close box (Apple art, loaded at run time, never shipped)
            Image {
                anchors.fill: parent
                source: art.window.closeBoxArt
                visible: source != ""
            }
            // everyone else: drawn here, a dark disc with a white ring and cross
            Rectangle {
                visible: art.window.closeBoxArt === ""
                anchors.centerIn: parent
                width: 21
                height: 21
                radius: width / 2
                border.width: 1.5
                border.color: "#f4f4f4"
                gradient: Gradient {
                    GradientStop { position: 0; color: "#4a4a4a" }
                    GradientStop { position: 1; color: "#141414" }
                }
                Repeater {
                    model: [45, -45]
                    Rectangle {
                        required property int modelData
                        anchors.centerIn: parent
                        width: 10
                        height: 2
                        radius: 1
                        color: "#f4f4f4"
                        rotation: modelData
                        antialiasing: true
                    }
                }
            }
        }

        // Arranging: every icon wobbles about its centre, each at its own pace (and starting a moment apart from its
        // neighbours), on the render thread (only animators in the group). One whole period of a sine wave of +-1.8 degrees
        // is three pieces whose speeds join up (0 -> -a rising out of rest, -a -> +a, +a -> 0 into the next period), so there
        // is no stall at the middle of the swing; it always runs to the end of its period, which ends at 0 upright, so a
        // stop leaves no tilt behind and no jump.
        Timer {
            id: jiggleStart
            interval: Math.round(Math.random() * 120)
            running: art.jiggle && !art.jiggling
            onTriggered: art.jiggling = true
        }
        SequentialAnimation {
            running: art.jiggling
            loops: Animation.Infinite
            alwaysRunToEnd: true
            RotationAnimator { target: iconBox; to: -1.8; duration: art.quarter; easing.type: Easing.OutSine }
            RotationAnimator { target: iconBox; to: 1.8; duration: art.quarter * 2; easing.type: Easing.InOutSine }
            RotationAnimator { target: iconBox; to: 0; duration: art.quarter; easing.type: Easing.InSine }
        }
        Connections {
            target: art
            function onJiggleChanged(): void {
                if (!art.jiggle) {
                    art.jiggling = false;
                }
            }
        }
    }

    Text {
        x: 5
        y: iconBox.y + iconBox.height + (art.window.table ? 8 : 5)
        width: art.width - 10
        height: window.labelHeight
        visible: !art.hideLabel
        horizontalAlignment: Text.AlignHCenter
        elide: Text.ElideRight
        text: art.isFolder ? art.folderName : (art.app ? art.app.name : "")
        color: "white"
        font.pixelSize: 12
        style: Text.Raised
        styleColor: Qt.rgba(0, 0, 0, 0.75)
    }
}
