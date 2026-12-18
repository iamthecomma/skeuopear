// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/*
    "Keep in Dock" in the Application Launcher's (Kickoff's) right-click menu, for apps in its lists AND its search
    results (KEEP1, user 2026-12-18 "I still have no add to dock button when right clicking an app").

    Kickoff has no public hook for its app menu (Plasma 6.8 kicker: actionlist.cpp createAddLauncherActionList). Its one
    Dock-like item, "Pin to Task Manager", shows when the FIRST applet in Kickoff's own panel whose id is in kicker's
    ContainmentInterface::m_knownTaskManagers (taskmanager, icontasks, expandingiconstaskmanager) has
    `supportsLaunchers` and hasLauncher(url) is false; choosing it calls addLauncher(url). Plasma 6 ships no applet with
    the third id, so this invisible package carries it and answers those calls with the Dock's (macdock) D-Bus:
    org.skeuopear.macdock /Launchpad keepInDock / dockApps / dockAppsChanged. The item's words come from a libkicker
    catalog under LANGUAGE=en_US@skeuopear (shell/dock/kickoff-bridge/README.md). Nothing of KDE is patched or copied.
    Kicker shows no item at all when hasLauncher is true, so there is no "Remove from Dock" here (the Dock's own menu,
    Launchpad and Dolphin have it).
*/
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.workspace.dbus as DBus

PlasmoidItem {
    id: root

    // read by kicker (ContainmentInterface::mayAddLauncher)
    readonly property bool supportsLaunchers: true
    // desktop ids kept in the Dock, from macdock (refreshed by its dockAppsChanged signal)
    property var kept: []

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: compactRepresentation
    compactRepresentation: Item {
        Layout.minimumWidth: 0
        Layout.preferredWidth: 0
        Layout.maximumWidth: 0
        Layout.minimumHeight: 0
        Layout.preferredHeight: 0
        Layout.maximumHeight: 0
    }
    fullRepresentation: Item {}

    // applications:org.kde.ark.desktop, file:///usr/share/applications/org.kde.ark.desktop → org.kde.ark (the Dock's id)
    function dockId(u: url): string {
        let s = u.toString();
        if (s.startsWith("applications:")) {
            s = s.slice(13);
        }
        s = decodeURIComponent(s.slice(s.lastIndexOf("/") + 1));
        return s.endsWith(".desktop") ? s.slice(0, -8) : s;
    }

    function hasLauncher(url: url): bool {
        return kept.indexOf(dockId(url)) >= 0;
    }

    function addLauncher(url: url): void {
        const id = dockId(url);
        kept = kept.concat([id]);   // until the Dock's signal arrives
        DBus.SessionBus.asyncCall({
            "service": "org.skeuopear.macdock", "path": "/Launchpad", "iface": "org.skeuopear.macdock.Launchpad",
            "member": "keepInDock", "signature": "(sb)",
            "arguments": [new DBus.string(id), new DBus.bool(true)],
        });
    }

    function refresh(): void {
        DBus.SessionBus.asyncCall({
            "service": "org.skeuopear.macdock", "path": "/Launchpad", "iface": "org.skeuopear.macdock.Launchpad",
            "member": "dockApps", "arguments": [],
        }, reply => { root.kept = reply.value ?? []; }, () => { root.kept = []; });
    }

    DBus.SignalWatcher {
        service: "org.skeuopear.macdock"
        path: "/Launchpad"
        iface: "org.skeuopear.macdock.Launchpad"
        function dbusdockAppsChanged(ids) {
            root.kept = ids;
        }
    }

    DBus.DBusServiceWatcher {
        busType: DBus.BusType.Session
        watchedService: "org.skeuopear.macdock"
        onRegisteredChanged: root.refresh()
    }

    Component.onCompleted: refresh()
}
