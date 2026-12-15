/*
    Launchpad's right-click menus inside the Dock (macdock): a real Qt menu from the Dock program (host.popupMenu,
    styled by the desktop's widget style like every other menu), instead of the widget's Plasma menu.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

import QtQuick

QtObject {
    id: root

    property Item visualParent
    readonly property bool opened: host.menuOpen

    property var shownItems: []
    property var shownAction: null

    // items: [{text, icon, separator, title, enabled, checkable, checked, run: function}] or app action items
    // ({text, icon, type, actionId}) run through `onAction`. Sub-menus are flattened under a title.
    function open(items: var, onAction: var, x: real, y: real): void {
        const flat = [];
        const add = list => {
            for (const item of list) {
                if (item.subActions) {
                    flat.push({ text: item.text, title: true });
                    add(item.subActions);
                } else {
                    flat.push(item);
                }
            }
        };
        add(items);
        shownItems = flat;
        shownAction = onAction;
        const p = visualParent ? visualParent.mapToItem(null, x, y) : Qt.point(x, y);
        host.popupMenu(flat.map(i => ({ text: i.text ?? "", icon: typeof i.icon === "string" ? i.icon : "",
                                        separator: i.separator === true || i.type === "separator",
                                        title: i.title === true || i.type === "title",
                                        enabled: i.enabled ?? true, checkable: i.checkable ?? false,
                                        checked: i.checked ?? false })), p.x, p.y);
    }

    property Connections chosen: Connections {
        target: host
        function onMenuChosen(index: int): void {
            const item = root.shownItems[index];
            if (!item) {
                return;
            }
            if (typeof item.run === "function") {
                item.run();
            } else if (root.shownAction) {
                root.shownAction(item.actionId, item.actionArgument);
            }
        }
    }
}
