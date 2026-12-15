/*
    Launchpad's apps and arrangement inside the Dock (macdock, MOD-REGISTRY §6 D3). The same logic as the old
    widget's main.qml (launchpad/package), fed by the Dock program (`host`, LaunchpadHost) instead of Kicker's
    models and the widget's configuration: host.apps (KDE's menu tree), host.layout / host.hiddenApps (macdockrc
    [Launchpad], imported once from the widget). Ids stay "applications:<desktop file>", so the arrangement carries over.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

pragma ComponentBehavior: Bound

import QtQuick
import QtCore

import "layout.js" as Layout

QtObject {
    id: launchpad

    required property var window

    // what is installed, by name: [{id, name, icon}]
    property var apps: []
    property var appById: ({})
    // app id -> KDE menu category, for the first arrangement's Utilities folder
    property var categoryOf: ({})
    // the arrangement on screen (layout.js pages)
    property var pages: [[]]
    readonly property var hiddenApps: host.hiddenApps

    function toggle(): void {
        if (window.visible && !window.closing) {
            window.dismiss();
        } else {
            takeAddRequests();
            refreshPages();
            window.open();
        }
    }

    function launch(id: string): void {
        host.launch(id);
    }

    function runAction(id: string, actionId: string, argument: var): void {
        host.runAction(id, actionId);
    }

    function actionsFor(id: string): var {
        return host.actionsFor(id);
    }

    property string testWallpaper: ""
    function wallpaperUrl(): string {
        return testWallpaper || host.wallpaperUrl();
    }

    // what the pages were last built from: opening Launchpad rebuilds them only if one changed
    property string builtLayout: "\u0001"
    property var builtApps: null
    property string builtHidden: ""
    property int builtPerPage: 0

    function refreshPages(): void {
        const json = host.layout;
        const hidden = host.hiddenApps;
        const per = window.perPage;
        if (json === builtLayout && apps === builtApps && String(hidden) === builtHidden && per === builtPerPage) {
            return;
        }
        const stored = Layout.parse(json);
        pages = Layout.keepFolderKeys(stored ? Layout.reconcile(stored, apps, hidden, per)
                                             : Layout.seed(apps.filter(a => hidden.indexOf(a.id) < 0), categoryOf, per), pages);
        if (!stored && apps.length) {
            save(pages);
            return;
        }
        remember();
        show();
    }

    function save(newPages: var): void {
        pages = newPages;
        host.layout = Layout.serialize(newPages);
        remember();
        show();
    }

    function remember(): void {
        builtLayout = host.layout;
        builtApps = apps;
        builtHidden = String(host.hiddenApps);
        builtPerPage = window.perPage;
    }

    // what the window draws, unless a drag is showing a preview
    function show(): void {
        if (!window.busy) {
            window.shownPages = pages;
        }
    }

    function hideApp(id: string): void {
        const hidden = Array.from(host.hiddenApps);
        if (hidden.indexOf(id) < 0) {
            hidden.push(id);
        }
        host.hiddenApps = hidden;
        save(Layout.remove(pages, id, window.perPage));
    }

    function showHiddenApps(): void {
        host.hiddenApps = [];
        save(Layout.reconcile(pages, apps, [], window.perPage));
    }

    // "Add to Launchpad": one removed app back, at the end of the last page (the background menu's list)
    function addApp(id: string): void {
        const hidden = Array.from(host.hiddenApps).filter(h => h !== id);
        host.hiddenApps = hidden;
        save(Layout.reconcile(pages, apps, hidden, window.perPage));
    }

    function resetArrangement(): void {
        host.hiddenApps = [];
        save(Layout.seed(apps, categoryOf, window.perPage));
    }

    // ---- shared with the Application Launcher ----
    // fedora-mac-desktop's Kickoff (kickoff/kickoff.patch) has "Add to Launchpad" in an app's right-click menu, and
    // reads ~/.config/fedora-mountain-lion/launchpad.conf: whether Launchpad is there, which apps it took out; it
    // appends the apps to bring back to "add", which Launchpad takes in when it next opens. Kept while that
    // Kickoff is installed (the hand-over puts the stock one back; then the background menu's list does it).
    property Settings shared: Settings {
        location: StandardPaths.writableLocation(StandardPaths.ConfigLocation) + "/fedora-mountain-lion/launchpad.conf"
        category: "Launchpad"
    }

    onHiddenAppsChanged: publishShared(true)
    Component.onCompleted: {
        publishShared(true);
        collect();
        testHook();
    }
    Component.onDestruction: publishShared(false)

    function publishShared(present: bool): void {
        shared.setValue("present", present);
        shared.setValue("hidden", JSON.stringify(Array.from(host.hiddenApps)));
        shared.sync();
    }

    function takeAddRequests(): void {
        shared.sync();
        let add = [];
        try {
            add = JSON.parse(shared.value("add", "[]"));
        } catch (e) {
            add = [];
        }
        if (!Array.isArray(add) || add.length === 0) {
            return;
        }
        shared.setValue("add", "[]");
        const before = Array.from(host.hiddenApps);
        const hidden = before.filter(id => add.indexOf(id) < 0);
        if (hidden.length !== before.length) {
            host.hiddenApps = hidden;
            save(Layout.reconcile(pages, apps, hidden, window.perPage));
        } else {
            publishShared(true);
        }
    }

    // ---- the apps ----

    property Connections appsWatch: Connections {
        target: host
        function onAppsChanged(): void { launchpad.collect(); }
    }

    function collect(): void {
        const list = [], byId = {}, cats = {};
        for (const h of host.apps) {
            const a = { id: h.id, name: h.name, icon: h.icon };
            list.push(a);
            byId[a.id] = a;
            cats[a.id] = h.category;
        }
        list.sort((x, y) => x.name.localeCompare(y.name));
        apps = list;
        appById = byId;
        categoryOf = cats;
        // also while hidden: the icons are built now, not during the first opening's zoom
        if (!window.busy) {
            refreshPages();
        }
    }

    // ---- tests (macdock/tools/nested.sh): $MACDOCK_LAUNCHPAD_TEST = {wallpaper, layout, steps} ----
    function testHook(): void {
        const test = host.testData();
        if (!test) {
            return;
        }
        if (test.wallpaper) {
            testWallpaper = test.wallpaper;
        }
        if (test.layout) {
            host.layout = JSON.stringify(test.layout);
        }
        if (test.steps) {
            testTimer.steps = test.steps;
            testTimer.start();
        }
    }

    property Timer testTimer: Timer {
        property var steps: []
        interval: 1500
        onTriggered: {
            if (!launchpad.window.visible) {
                console.log("TESTSTEP", "open", "\"\"");
                launchpad.toggle();
            }
            launchpad.window.runTestSteps(steps);
        }
    }
}
