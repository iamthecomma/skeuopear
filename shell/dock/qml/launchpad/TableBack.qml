/*
    Pearluminium's Launchpad, the wooden table (DECISIONS 2026-11-25 Q4; redone after the user's D2 answers), back half:
    what lies under the apps. The desktop sinks away (its picture shrinks into the dark and dims), and a felt cover is
    pulled down over it from the top edge of the screen like a drawer, carrying the apps as chips; its wooden front
    (TableFront.qml) lands along the bottom. Open, the felt reaches the top, left and right edges; the only wood is the
    drawer's front at the bottom. One lamp above the upper left lights the felt (a soft pool fading to the far corner);
    the chips carry their own light and shadows from the same lamp (ChipProvider).
    No 3D, no blur: flat pictures and drawn shadows, moved by render-thread Animators (LaunchpadWindow's tableOpen /
    tableClose). Wood and felt: the user's pick in Atelier (~/.config/macdock/skin.json), else our own art.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

import QtQuick

Item {
    id: back

    required property var window
    required property var geo           // tableGeometry: the felt and the drawer's front
    property alias depth: depth
    property alias desk: desk
    property alias deskShade: deskShade
    property alias felt: felt
    property alias lamp: lamp
    property alias rimShadow: rimShadow

    anchors.fill: parent

    // where the desktop sinks to: the dark under the table
    Rectangle {
        id: depth
        anchors.fill: parent
        color: "#050403"
        opacity: 0
    }

    // the desktop: the same picture as the desktop's wallpaper (full size: it stays sharp while it sinks), shrinking
    // away about the centre. Starts transparent: the first frame is the real desktop, then its windows fade out under it.
    Item {
        id: desk
        width: back.width
        height: back.height
        opacity: 0
        transformOrigin: Item.Center
        Image {
            anchors.fill: parent
            source: back.window.wallpaperSource
            fillMode: Image.PreserveAspectCrop
            sourceSize: Qt.size(back.width, back.height)
            asynchronous: true
        }
        // deeper is darker, and darkest toward its edges (the table's shadow falls on it from every side)
        Rectangle {
            id: deskShade
            anchors.fill: parent
            color: "#000000"
            opacity: 0
        }
        Image {
            anchors.fill: parent
            source: "qrc:/art/pear/vignette.png"
            smooth: true
            opacity: Math.min(1, deskShade.opacity * 2.4)
        }
    }

    // the drawer front's shadow on the sunken desktop below it, as it comes down (the lamp is above: it falls downward)
    Rectangle {
        id: rimShadow
        y: back.geo.rimH
        width: back.width
        height: 34
        opacity: 0
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.rgba(0, 0, 0, 0.72) }
            GradientStop { position: 0.3; color: Qt.rgba(0, 0, 0, 0.34) }
            GradientStop { position: 1; color: Qt.rgba(0, 0, 0, 0) }
        }
    }

    // the felt cover: the whole screen above the drawer's front, hidden above the top edge until it is pulled down
    Item {
        id: felt
        visible: back.window.drawerOut
        y: -back.geo.feltH
        width: back.width
        height: back.geo.feltH
        clip: true

        Surface {
            anchors.fill: parent
            part: back.window.skinParts.felt
            tiled: back.window.skinParts.feltTiled
        }
        // the lamp: a soft pool of light toward the upper left, the felt falling into shade toward the lower right.
        // It belongs to the room, not to the cloth: it stays where it is on the screen while the felt slides under it
        // (its own Animator runs opposite to the felt's: a binding to felt.y would only follow at the end of the move)
        Image {
            id: lamp
            y: back.height
            width: back.width
            height: back.height
            source: "qrc:/art/pear/lamp.png"
            smooth: true
        }
        // the felt's lower edge tucks under the drawer's front
        Rectangle {
            y: parent.height - height
            width: parent.width
            height: 3
            color: Qt.rgba(0, 0, 0, 0.35)
        }
    }

    // a part of the table: a material tile from Atelier (drawn at half its pixel size: they are made at 2x) laid from
    // the screen's corner, or a picture laid once over the whole screen (cropped, centred)
    component Surface: Item {
        id: surface
        property string part
        property bool tiled: true
        clip: true
        Image {
            visible: surface.tiled
            width: back.width * 2
            height: back.height * 2
            scale: 0.5
            transformOrigin: Item.TopLeft
            source: visible ? surface.part : ""
            fillMode: Image.Tile
            smooth: true
            mipmap: true
            asynchronous: true
        }
        Image {
            visible: !surface.tiled
            width: back.width
            height: back.height
            source: visible ? surface.part : ""
            fillMode: Image.PreserveAspectCrop
            sourceSize: Qt.size(back.width, back.height)
            smooth: true
            asynchronous: true
        }
    }
}
