/*
    An open Launchpad folder (fedora-mac-desktop, launchpad/): a band below the folder's
    row with a notch pointing up at it, the folder's name (click to rename) and its apps.
    Drag an app inside the panel to reorder it, out of the panel to take it out of the folder.

    The panel works from a copy of the folder taken when it opens (load()): while an app is
    dragged out, the arrangement changes under it, and the delegate holding the drag must not
    be destroyed before the button is released.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

pragma ComponentBehavior: Bound

import QtQuick

import "layout.js" as Layout

Item {
    id: panel

    required property var window

    property string folderKey: ""           // layout.js folder key (without "f:")
    property string folderName: ""
    property var items: []
    property var previewItems: null
    property int dropIndex: -1
    property int page: 0
    property int row: 0
    property int col: 0

    readonly property alias nameField: nameInput
    readonly property bool renaming: !nameInput.readOnly
    readonly property var shownItems: previewItems || items
    readonly property int itemRows: Math.max(1, Math.ceil(shownItems.length / window.columns))
    readonly property int visibleRows: Math.min(itemRows, 3)
    readonly property real titleHeight: 48
    readonly property real fullHeight: titleHeight + visibleRows * window.cellH + 8
    // where the panel would start, and how far everything above moves up to keep it on screen
    readonly property real naturalY: window.gridTop + (row + 1) * window.cellH
    readonly property real lift: Math.max(0, naturalY + fullHeight - (window.height - window.insetBottom - Math.round(window.areaH * 0.09)))

    // true while load() sets a new folder up: the wipe's frames take the new size at once, so the next opening starts
    // fully closed (animated, the frames moved from the previous folder's size and the panel started partly open)
    property bool snap: false

    function load(entry: var, slot: var): void {
        snap = true;
        folderKey = entry.key;
        folderName = entry.name;
        // the same apps as last time: keep the cells (making them is most of opening's cost)
        if (items.join("\n") !== entry.items.join("\n")) {
            items = entry.items.slice();
        }
        previewItems = null;
        dropIndex = -1;
        page = slot.page;
        row = Math.floor(slot.index / window.columns);
        col = slot.index % window.columns;
        nameInput.text = entry.name;
        nameInput.readOnly = true;
        grid.contentY = 0;
        snap = false;
    }

    function editName(): void {
        nameInput.readOnly = false;
        nameInput.forceActiveFocus();
        nameInput.selectAll();
    }

    function commitName(): void {
        if (!folderKey || nameInput.readOnly) {
            return;
        }
        nameInput.readOnly = true;
        const name = nameInput.text.trim() || folderName;
        nameInput.text = name;
        if (name !== folderName) {
            folderName = name;
            window.launchpad.save(Layout.renameFolder(window.launchpad.pages, folderKey, name));
        }
        window.searchFocus();
    }

    function dragOver(pos: point): void {
        const p = grid.contentItem.mapFromItem(window.contentItem, pos.x, pos.y);
        const c = Math.max(0, Math.min(window.columns - 1, Math.floor((p.x - window.sideMargin) / window.cellW)));
        const r = Math.max(0, Math.floor(p.y / window.cellH));
        const index = Math.min(items.length - 1, r * window.columns + c);
        if (index !== dropIndex) {
            dropIndex = index;
            const next = items.filter(id => id !== window.dragId);
            next.splice(index, 0, window.dragId);
            previewItems = next;
        }
    }

    // where the cell for the dropped app sits on the stage (its top left), for the icon flying into it
    function dropCell(): var {
        const index = previewItems && dropIndex >= 0 ? dropIndex : items.indexOf(window.dragId);
        if (index < 0) {
            return null;
        }
        const y = panel.y - (window.folderShown ? lift : 0) + titleHeight + Math.floor(index / window.columns) * window.cellH - grid.contentY;
        return Qt.point(window.sideMargin + (index % window.columns) * window.cellW, y);
    }

    function dropResult(): var {
        let result = window.launchpad.pages;
        if (previewItems && dropIndex >= 0) {
            result = Layout.reorderInFolder(result, folderKey, window.dragId, dropIndex);
            items = previewItems;
        }
        previewItems = null;
        dropIndex = -1;
        return result;
    }

    x: 0
    y: naturalY
    width: window.width
    height: fullHeight
    visible: window.openFolder !== ""

    // Same time and curve for everything that belongs to the folder opening (the panel's wipe, the rows it pushes
    // apart, the dimming of the tiles), so the rows below ride exactly on the panel's uncovered edge. The previous
    // (the Mac's) motion and timing: 280 ms OutCubic both ways (Motion.growDuration/growEasing as a Bezier).
    readonly property int openMs: Motion.growDuration
    readonly property int closeMs: Motion.growDuration
    readonly property var openCurve: [0.33, 1, 0.68, 1, 1, 1]
    readonly property var closeCurve: [0.33, 1, 0.68, 1, 1, 1]

    // Opens like the Mac's folder: the grid splits under the folder's row and the band is uncovered
    // from the top down while the rows below slide away. On the render thread, without a relayout per frame: a
    // full-height clipping frame slides down from above the row while the panel inside slides up by the same
    // amount, so the panel stands still and is uncovered from the top. (L3 had replaced this with a zoom from the
    // icon, 2026-11-10; restored 2026-11-11 at the user's request, keeping L3's fixes: the lift below, the end
    // hook, the rows and dimming on the panel's curve.)
    // The panel keeps its place; when it would run off the screen the whole thing (and the rows above it) lifts,
    // together. Its own item, so loading another folder never animates the panel from the previous one's place.
    Item {
        id: lifter
        width: panel.width
        height: panel.fullHeight
        y: window.folderShown ? -panel.lift : 0
        Behavior on y { enabled: window.visible;
            YAnimator {
                duration: window.folderShown ? panel.openMs : panel.closeMs
                easing.type: Easing.BezierSpline
                easing.bezierCurve: window.folderShown ? panel.openCurve : panel.closeCurve
            }
        }

        // the notch, the same texture as the band, pointing at the folder
        Item {
            id: notch
            width: 30
            height: 15
            y: -height + 1
            x: Math.round(window.sideMargin + panel.col * window.cellW + window.cellW / 2 - width / 2)
            clip: true
            opacity: window.folderShown ? 1 : 0
            Behavior on opacity { enabled: window.visible;
                OpacityAnimator {
                    duration: window.folderShown ? panel.openMs : panel.closeMs
                    easing.type: Easing.BezierSpline
                    easing.bezierCurve: window.folderShown ? panel.openCurve : panel.closeCurve
                }
            }
            Item {
                width: 21
                height: 21
                x: (notch.width - width) / 2
                y: notch.height - height / 2 + 1
                rotation: 45
                clip: true
                Image {
                    x: -20
                    y: -20
                    width: 64
                    height: 64
                    rotation: -45
                    fillMode: Image.Tile
                    source: window.bandTexture
                }
            }
        }

    Item {
        id: reveal
        width: panel.width
        height: panel.fullHeight
        clip: true
        y: window.folderShown ? 0 : -panel.fullHeight
        Behavior on y {
            enabled: window.visible && (!panel.snap)
            YAnimator {
                duration: window.folderShown ? panel.openMs : panel.closeMs
                easing.type: Easing.BezierSpline
                easing.bezierCurve: window.folderShown ? panel.openCurve : panel.closeCurve
                onRunningChanged: {
                    if (!running) {
                        window.folderAnimationEnded();
                    }
                }
            }
        }

    Item {
        id: body
        width: panel.width
        height: panel.fullHeight
        y: window.folderShown ? 0 : panel.fullHeight
        Behavior on y {
            enabled: window.visible && (!panel.snap)
            YAnimator {
                duration: window.folderShown ? panel.openMs : panel.closeMs
                easing.type: Easing.BezierSpline
                easing.bezierCurve: window.folderShown ? panel.openCurve : panel.closeCurve
            }
        }

        Rectangle {
            width: parent.width
            height: panel.fullHeight
            color: "#2a2c2f"
        }
        Image {
            width: parent.width
            height: panel.fullHeight
            fillMode: Image.Tile
            source: window.bandTexture
        }
        // the shadows the grid casts on the band at the top and bottom edges
        Rectangle {
            width: parent.width
            height: 10
            gradient: Gradient {
                GradientStop { position: 0; color: Qt.rgba(0, 0, 0, 0.55) }
                GradientStop { position: 1; color: "transparent" }
            }
        }
        Rectangle {
            width: parent.width
            height: 10
            y: panel.fullHeight - height
            gradient: Gradient {
                GradientStop { position: 0; color: "transparent" }
                GradientStop { position: 1; color: Qt.rgba(0, 0, 0, 0.5) }
            }
        }

        // the name's field shows while it is being edited (a soft dark pill fading in), and goes when it is kept
        Rectangle {
            x: nameInput.x - 9
            y: nameInput.y - 4
            width: Math.min(window.width - 2 * window.sideMargin, Math.max(90, nameInput.contentWidth + 18))
            height: nameInput.height + 8
            radius: height / 2
            color: Qt.rgba(0, 0, 0, 0.3)
            border.color: Qt.rgba(1, 1, 1, 0.28)
            opacity: nameInput.readOnly ? 0 : 1
            Behavior on opacity { enabled: window.visible; OpacityAnimator { duration: 140 } }
        }

        // the name: click to rename, Return to keep
        TextInput {
            id: nameInput
            x: window.sideMargin + 6
            y: 14
            width: window.width - 2 * window.sideMargin
            readOnly: true
            font.pixelSize: 19
            font.bold: true
            color: "white"
            selectionColor: "#5d85b8"
            onAccepted: panel.commitName()
            onActiveFocusChanged: {
                if (!activeFocus) {
                    panel.commitName();
                }
            }
            MouseArea {
                anchors.fill: parent
                enabled: nameInput.readOnly
                onClicked: panel.editName()
            }
        }

        Flickable {
            id: grid
            y: panel.titleHeight
            width: parent.width
            height: panel.visibleRows * window.cellH
            contentWidth: width
            contentHeight: panel.itemRows * window.cellH
            interactive: panel.itemRows > panel.visibleRows && !window.busy
            clip: true

            Repeater {
                // by id, so a delegate survives a reorder preview (and keeps a drag going)
                model: panel.items
                delegate: Item {
                    id: cell

                    required property string modelData
                    readonly property int shownIndex: panel.shownItems.indexOf(modelData)
                    readonly property bool dragged: window.dragId === modelData || window.dropCellId === modelData

                    width: window.cellW
                    height: window.cellH
                    x: window.sideMargin + (shownIndex % window.columns) * window.cellW
                    y: Math.floor(shownIndex / window.columns) * window.cellH
                    opacity: dragged ? 0 : 1
                    // reorders slide; a new cell just stands in its place (its index is -1 for a moment while it is
                    // made, and every cell of a folder opening for the first time swept out of that one spot)
                    property bool placed: false
                    Component.onCompleted: Qt.callLater(() => cell.placed = true)
                    Behavior on x { enabled: window.visible && (cell.placed); XAnimator { duration: Motion.sweepDuration; easing.type: Motion.sweepEasing } }
                    Behavior on y { enabled: window.visible && (cell.placed); YAnimator { duration: Motion.sweepDuration; easing.type: Motion.sweepEasing } }

                    TileArt {
                        window: panel.window
                        appId: cell.modelData
                        jiggle: window.editing && !cell.dragged
                    }

                    MouseArea {
                        x: (window.cellW - window.iconSize) / 2 - 6
                        y: window.iconTop - 6
                        width: window.iconSize + 12
                        height: window.iconSize + window.labelHeight + 12
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        preventStealing: true
                        property point pressPos
                        property bool dragging: false

                        onPressed: mouse => {
                            pressPos = Qt.point(mouse.x, mouse.y);
                            dragging = false;
                        }
                        onPositionChanged: mouse => {
                            if (!pressed || mouse.buttons !== Qt.LeftButton) {
                                return;
                            }
                            const p = mapToItem(window.contentItem, mouse.x, mouse.y);
                            if (!dragging && Math.hypot(mouse.x - pressPos.x, mouse.y - pressPos.y) > 8) {
                                dragging = true;
                                window.beginDrag("", cell.modelData, panel.folderKey, p,
                                                 Qt.point(mouse.x + x - (window.cellW - window.iconSize) / 2,
                                                          mouse.y + y - window.iconTop));
                            }
                            if (dragging) {
                                window.updateDrag(p);
                            }
                        }
                        onReleased: {
                            if (dragging) {
                                dragging = false;
                                window.endDrag();
                            }
                        }
                        onCanceled: {
                            if (dragging) {
                                dragging = false;
                                window.cancelDrag();
                            }
                        }
                        onPressAndHold: mouse => {
                            if (!dragging && mouse.button === Qt.LeftButton) {
                                window.editing = true;
                            }
                        }
                        onClicked: mouse => {
                            if (dragging) {
                                return;
                            }
                            if (mouse.button === Qt.RightButton) {
                                window.appMenu(cell.modelData, mapToItem(window.contentItem, mouse.x, mouse.y), false);
                            } else if (!window.editing) {
                                window.launch(cell.modelData);
                            }
                        }
                    }
                }
            }
        }
    }
    }
    }
}
