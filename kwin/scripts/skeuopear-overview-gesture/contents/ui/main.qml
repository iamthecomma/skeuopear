/*
    Skeuopear Overview gesture (TP2 2026-12-18) — KWin QML script, no C++.
    SPDX-License-Identifier: GPL-3.0-or-later

    Why: on the 2015's trackpad libinput reads 44 % of 4-finger swipes UP as a pinch (TP1-FINDINGS), and KWin 6.8
    hard-codes Overview = 4-finger up. 3-finger verticals were never misread (0 of 34). So, as on the Mac:
      3-finger up   -> KWin's "Cycle Overview" shortcut: desktop -> Overview -> Grid (what 4-finger up does)
      3-finger down -> "Cycle Overview Opposite", ONLY while the overview effect is active: Grid -> Overview -> desktop
    KWin's own 4-finger up/down stay as they are.
    Fires on release when the swipe travelled > 10 % of KWin's 200-unit swipe (the threshold KWin's own Overview gesture
    uses); KWin reports such a swipe as "cancelled" (it triggers only at 100 %), so cancelled counts too. It does not
    follow the finger (Overview's partial state is private to its C++ plugin); the 300 ms Overview animation runs on release.
    Conflict: KWin's virtual desktops also take 3-finger up/down, but only when there is more than one row. With more
    than one row this script steps aside (the user chose a grid: 3-finger up/down = desktop above/below, 4-finger up =
    Overview). Skeuopear's new-user default is one row (kwin/data/xdg/kwinrc [Desktops] Rows=1).
    Switch: skeuopearrc [Gestures] ThreeFingerOverview=true|false (~/.config wins over /etc/xdg; read at every swipe,
    so it is live). Off -> nothing here reacts. Log lines start "skeuopear-overview-gesture:".
*/
import QtQuick
import QtCore
import org.kde.kwin

Item {
    id: root

    property real upSeen: 0
    property real downSeen: 0
    readonly property real threshold: 0.10

    function log(s) { console.info("skeuopear-overview-gesture: " + s); }

    // skeuopearrc cascade like KConfig: the first config dir (user first, then XDG_CONFIG_DIRS) holding the key wins
    function enabled() {
        const dirs = StandardPaths.standardLocations(StandardPaths.GenericConfigLocation);
        for (let i = 0; i < dirs.length; i++) {
            cfg.location = dirs[i].toString().replace(/\/$/, "") + "/skeuopearrc";
            cfg.sync();
            const v = cfg.value("ThreeFingerOverview", undefined);
            if (v !== undefined && v !== null && String(v) !== "")
                return String(v).toLowerCase() !== "false";
        }
        return true;
    }
    Settings { id: cfg; category: "Gestures" }

    function allowed(dir, seen) {
        if (seen <= threshold) { log(dir + " ignored: progress " + seen.toFixed(3)); return false; }
        if (Workspace.desktopGridHeight > 1) { log(dir + " ignored: " + Workspace.desktopGridHeight + " desktop rows (KWin's)"); return false; }
        if (!enabled()) { log(dir + " ignored: skeuopearrc [Gestures] ThreeFingerOverview=false"); return false; }
        return true;
    }
    function invoke(name) {
        shortcut.arguments = [name];
        shortcut.call();
        log("invoke " + name);
    }
    function up(seen) {
        if (allowed("up", seen)) invoke("Cycle Overview");
    }
    function down(seen) {
        if (allowed("down", seen)) activeQuery.call();   // -> onFinished: only when the overview is open
    }

    DBusCall {
        id: shortcut
        service: "org.kde.kglobalaccel"; path: "/component/kwin"
        dbusInterface: "org.kde.kglobalaccel.Component"; method: "invokeShortcut"
        onFailed: root.log("invokeShortcut failed")
    }
    DBusCall {
        id: activeQuery
        service: "org.kde.KWin"; path: "/Effects"
        dbusInterface: "org.freedesktop.DBus.Properties"; method: "Get"
        arguments: ["org.kde.kwin.Effects", "activeEffects"]
        onFinished: (returnValue) => {
            const active = String(returnValue[0]).split(",");
            root.log("down: active effects [" + active + "]");
            if (active.indexOf("overview") >= 0) root.invoke("Cycle Overview Opposite");
        }
        onFailed: root.log("activeEffects query failed")
    }

    SwipeGestureHandler {
        id: upHandler
        direction: SwipeGestureHandler.Up; fingerCount: 3
        deviceType: SwipeGestureHandler.Touchpad
        onProgressChanged: root.upSeen = progress
        onActivated: { const s = 1; root.upSeen = 0; root.up(s); }
        onCancelled: { const s = root.upSeen; root.upSeen = 0; root.up(s); }
    }
    SwipeGestureHandler {
        id: downHandler
        direction: SwipeGestureHandler.Down; fingerCount: 3
        deviceType: SwipeGestureHandler.Touchpad
        onProgressChanged: root.downSeen = progress
        onActivated: { const s = 1; root.downSeen = 0; root.down(s); }
        onCancelled: { const s = root.downSeen; root.downSeen = 0; root.down(s); }
    }

    Component.onCompleted: log("loaded; rows=" + Workspace.desktopGridHeight + " enabled=" + enabled())
}
