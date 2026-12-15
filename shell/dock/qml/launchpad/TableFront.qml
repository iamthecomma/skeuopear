/*
    Pearluminium's Launchpad, the wooden table, front half (TableBack.qml has the story): the drawer's front, the only
    wood on screen (user, D2: "The sides must have no wood, only the bottom"). It pulls the felt down from the top edge
    and comes to rest along the bottom of the screen: a thick walnut board, its top edge catching the lamp's light from
    the upper left, a routed finger groove in its middle. Drawn shadows only.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

import QtQuick

Item {
    id: front

    required property var window
    required property var geo
    property alias rim: rim

    anchors.fill: parent

    Item {
        id: rim
        y: -front.geo.rimH
        width: front.width
        height: front.geo.rimH
        opacity: 0

        // the wood: a tile from Atelier at half its pixel size (grain across), or a picture cropped to the board
        Item {
            anchors.fill: parent
            clip: true
            Image {
                visible: front.window.skinParts.woodTiled
                width: parent.width * 2
                height: parent.height * 2
                scale: 0.5
                transformOrigin: Item.TopLeft
                source: visible ? front.window.skinParts.wood : ""
                fillMode: Image.Tile
                smooth: true
                mipmap: true
                asynchronous: true
            }
            Image {
                visible: !front.window.skinParts.woodTiled
                anchors.fill: parent
                source: visible ? front.window.skinParts.wood : ""
                fillMode: Image.PreserveAspectCrop
                sourceSize: Qt.size(width, height)
                smooth: true
                asynchronous: true
            }
        }
        // the lamp from the upper left: the board's left end a touch brighter than its right
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0; color: Qt.rgba(1, 0.9, 0.75, 0.10) }
                GradientStop { position: 0.45; color: Qt.rgba(0, 0, 0, 0) }
                GradientStop { position: 1; color: Qt.rgba(0, 0, 0, 0.22) }
            }
        }
        // a rounded front edge: lit along the top, turning away into shade at the bottom
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0; color: Qt.rgba(1, 0.88, 0.72, 0.34) }
                GradientStop { position: 0.10; color: Qt.rgba(1, 0.88, 0.72, 0.10) }
                GradientStop { position: 0.22; color: Qt.rgba(0, 0, 0, 0) }
                GradientStop { position: 0.7; color: Qt.rgba(0, 0, 0, 0.08) }
                GradientStop { position: 1; color: Qt.rgba(0, 0, 0, 0.42) }
            }
        }
        Rectangle { width: parent.width; height: 1; color: Qt.rgba(1, 0.92, 0.78, 0.55) }
        Rectangle { y: 1; width: parent.width; height: 1; color: Qt.rgba(1, 0.9, 0.75, 0.18) }
        Rectangle { y: parent.height - 1; width: parent.width; height: 1; color: Qt.rgba(0, 0, 0, 0.75) }

        // the finger groove: a long slot routed into the board, its upper wall in shade (the lamp is above), its lower
        // lip lit; no metal, no handle
        Item {
            id: groove
            readonly property int w: 150
            readonly property int h: 12
            x: Math.round((parent.width - w) / 2)
            y: Math.round((parent.height - h) / 2) + 1
            width: w
            height: h
            Rectangle {
                anchors.fill: parent
                radius: height / 2
                gradient: Gradient {
                    GradientStop { position: 0; color: Qt.rgba(0.04, 0.02, 0.01, 0.88) }
                    GradientStop { position: 0.55; color: Qt.rgba(0.12, 0.06, 0.03, 0.55) }
                    GradientStop { position: 1; color: Qt.rgba(0.35, 0.22, 0.12, 0.35) }
                }
            }
            // the lit lower lip
            Rectangle {
                x: parent.height / 2
                y: parent.height
                width: parent.width - parent.height
                height: 1
                color: Qt.rgba(1, 0.88, 0.7, 0.35)
            }
            // the sharp upper cut
            Rectangle {
                x: parent.height / 2
                y: -1
                width: parent.width - parent.height
                height: 1
                color: Qt.rgba(0, 0, 0, 0.45)
            }
        }
    }
}
