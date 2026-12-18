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
    MC1 2026-12-18: the C++ effect kwin/effects/skeuopear_missioncontrol now drives the Overview WHILE the fingers move;
    these two handlers step aside whenever that effect is loaded (checked at each release) and stay only as the fallback.
    (The effect's 3-finger up while the Overview is open does nothing, as on the Mac; this fallback still cycles to Grid.)
    Conflict: KWin's virtual desktops also take 3-finger up/down, but only when there is more than one row. With more
    than one row this script steps aside (the user chose a grid: 3-finger up/down = desktop above/below, 4-finger up =
    Overview). Skeuopear's new-user default is one row (kwin/data/xdg/kwinrc [Desktops] Rows=1).
    Switch: skeuopearrc [Gestures] MissionControlFingers=3|4|0 (MC1; absent -> the old ThreeFingerOverview=true|false,
    false = 4; ~/.config wins over /etc/xdg; read at every swipe, so it is live). Not 3 -> nothing here reacts. Log lines start "skeuopear-overview-gesture:".

    Launchpad pinch (SPACES2 2026-12-18), as on the Mac: thumb + 3 fingers pinched together = open Launchpad, spread =
    close it. Launchpad FOLLOWS the fingers (LPAD1 2026-12-18): every pinch step goes to the Dock's D-Bus
    org.skeuopear.macdock /Launchpad SetProgress(0..1) (how far towards opening, or closing when it is up); on release
    Commit() when it went far enough, else Cancel() (back to where it was); the Dock plays the rest of its animation.
    The first step of a pinch decides what it does (open, close or nothing) and the end is judged on the LAST progress,
    the picture on screen, not the furthest one.
    Guard (TP1-FINDINGS): libinput read 8 of 18 four-finger swipes UP on the 2015 as an EXPANDING pinch, scale 1.01-1.08.
    So open = CONTRACTING only, past 35 % (scale <= 0.93; a deliberate pinch goes well past); close = expanding past 50 %
    (scale >= 1.10, above every misread seen) and only while Launchpad is up; pinch-in while it is up does nothing.
    Switch: skeuopearrc [Gestures] PinchLaunchpad=true|false (same cascade, read at every pinch).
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
    function raw(key) {
        const dirs = StandardPaths.standardLocations(StandardPaths.GenericConfigLocation);
        for (let i = 0; i < dirs.length; i++) {
            cfg.location = dirs[i].toString().replace(/\/$/, "") + "/skeuopearrc";
            cfg.sync();
            const v = cfg.value(key, undefined);
            if (v !== undefined && v !== null && String(v) !== "")
                return String(v);
        }
        return undefined;
    }
    function enabled(key) {
        const v = raw(key || "ThreeFingerOverview");
        return v === undefined || v.toLowerCase() !== "false";
    }
    // [Gestures] MissionControlFingers 3|4|0, else the old ThreeFingerOverview (false = 4): the same rule as the C++
    // reader kwin/effects/common/skeuopear_gestures.h (MC1)
    function missionControlFingers() {
        const v = raw("MissionControlFingers");
        if (v !== undefined) { const n = parseInt(v); return (n === 3 || n === 4) ? n : 0; }
        return enabled("ThreeFingerOverview") ? 3 : 4;
    }
    Settings { id: cfg; category: "Gestures" }

    function allowed(dir, seen) {
        if (seen <= threshold) { log(dir + " ignored: progress " + seen.toFixed(3)); return false; }
        if (Workspace.desktopGridHeight > 1) { log(dir + " ignored: " + Workspace.desktopGridHeight + " desktop rows (KWin's)"); return false; }
        const f = missionControlFingers();
        if (f !== 3) { log(dir + " ignored: skeuopearrc [Gestures] MissionControlFingers=" + f); return false; }
        return true;
    }
    function invoke(name) {
        shortcut.arguments = [name];
        shortcut.call();
        log("invoke " + name);
    }
    // MC1: the C++ effect skeuopear_missioncontrol drives the Overview WHILE the fingers move; this on-release fallback
    // only runs when that effect is not loaded (e.g. a KWin update before its rebuild: the plugin refuses another KWin)
    function up(seen) {
        if (allowed("up", seen)) { mcQuery.dir = "up"; mcQuery.call(); }
    }
    function down(seen) {
        if (allowed("down", seen)) { mcQuery.dir = "down"; mcQuery.call(); }
    }
    DBusCall {
        id: mcQuery
        property string dir: ""
        service: "org.kde.KWin"; path: "/Effects"
        dbusInterface: "org.kde.kwin.Effects"; method: "isEffectLoaded"
        arguments: ["skeuopear_missioncontrol"]
        onFinished: (returnValue) => {
            if (returnValue[0] === true) { root.log(dir + ": skeuopear_missioncontrol follows the fingers"); return; }
            if (dir === "up") root.invoke("Cycle Overview");
            else activeQuery.call();                        // -> onFinished: only when the overview is open
        }
        onFailed: root.log("isEffectLoaded query failed")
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

    // ---- Launchpad pinch ----
    readonly property real pinchOpen: 0.35
    readonly property real pinchClose: 0.50
    // this pinch: which handler ("in"/"out") and what it does ("open", "close" or "none"); "" between pinches
    property string pinchDir: ""
    property string pinchMode: ""
    property real pinchLast: 0
    // MC2 2026-12-18, the user's video-scrub rule (twin of kwin/effects/common/skeuopear_flick.h, same numbers): on
    // release a FAST pinch (>= 1.5 pinch-lengths/s of what Launchpad SHOWS, over the last 80 ms) goes the way the fingers
    // moved (open/close on, or back when flicked back); a SLOW one goes on only past half of what it shows. The misread
    // guard stays: never commits below pinchOpen/pinchClose of KWin's progress.
    readonly property real flickSpeed: 1.5
    readonly property real flickWindow: 80
    property var pinchSamples: []           // [ms, shown 0..1]
    function flickSpeedNow(samples, now) {
        if (samples.length === 0 || samples[samples.length - 1][0] < now - flickWindow) return 0;
        const end = samples[samples.length - 1];
        let i = samples.findIndex(s => s[0] >= end[0] - flickWindow);
        if (i > 0) i -= 1;                   // anchor one sample earlier (a single fast step still has a time base)
        const dt = (end[0] - samples[i][0]) / 1000;
        return dt > 0.004 ? (end[1] - samples[i][1]) / dt : 0;
    }
    // the Dock's Launchpad: its own full-screen layer surface (the same test as the Dock's dock-above script)
    function launchpadUp() {
        return Workspace.stackingOrder.some(w => w.resourceClass === "macdock" && w.output
            && w.frameGeometry.width >= w.output.geometry.width && w.frameGeometry.height >= w.output.geometry.height);
    }
    // What Launchpad SHOWS follows the whole pinch (LPAD2 2026-12-18): KWin's progress is |scale - 1| / 0.2, full at scale
    // 0.8 / 1.2; his recorded pinches (2015, libinput 1.32) got there 32-77 ms into a 130-250 ms pinch, so Launchpad was
    // drawn in 2 frames (about 30 %, then 100 %) and the rest of the pinch moved nothing. Back to the scale, then the share
    // of a whole pinch: in to scale 0.5, out to 1.6 (his pinches end at 0.35-0.72, median 0.53; spreads at 1.32-2.06,
    // median 1.68). The Commit/Cancel decision stays on KWin's progress (pinchLast, thresholds above: misread guard).
    readonly property real pinchInFull: 0.5
    readonly property real pinchOutFull: 1.6
    function pinchShown(dir, progress) {
        const d = 0.2 * Math.max(0, progress);       // |scale - 1|
        return Math.min(1, dir === "in" ? d / (1 - pinchInFull) : d / (pinchOutFull - 1));
    }
    function pinchMove(dir, progress) {
        if (pinchDir !== "" && pinchDir !== dir) return;    // the other handler, cancelled by KWin
        if (pinchDir === "") {
            pinchDir = dir;
            if (!enabled("PinchLaunchpad")) { pinchMode = "none"; log("pinch " + dir + " ignored: skeuopearrc [Gestures] PinchLaunchpad=false"); }
            else {
                const up = launchpadUp();
                pinchMode = dir === "in" ? (up ? "none" : "open") : (up ? "close" : "none");
                log("pinch " + dir + " starts: " + pinchMode + " (Launchpad " + (up ? "up" : "not up") + ")");
            }
        }
        if (pinchMode === "none") return;
        pinchLast = Math.min(1, Math.max(0, progress));
        const shown = pinchShown(dir, progress), now = Date.now();
        pinchSamples.push([now, shown]);
        while (pinchSamples.length > 2 && pinchSamples[1][0] < now - 250) pinchSamples.shift();
        call("SetProgress", [shown]);
    }
    function pinchEnd(dir, full) {
        if (pinchDir !== dir) return;                        // a handler KWin dropped when the pinch chose a direction
        const mode = pinchMode, seen = full ? 1 : pinchLast, samples = pinchSamples;
        pinchDir = ""; pinchMode = ""; pinchLast = 0; pinchSamples = [];
        if (mode === "none" || mode === "") return;
        const need = mode === "open" ? pinchOpen : pinchClose;
        const shown = samples.length ? samples[samples.length - 1][1] : 0;
        const speed = flickSpeedNow(samples, Date.now());
        const fast = Math.abs(speed) >= flickSpeed;
        // KWin reports full (activated) once the fingers reach its end: then what it shows and the speed decide
        const commit = seen >= need && (fast ? speed > 0 : shown >= 0.5);
        call(commit ? "Commit" : "Cancel", []);
        log("pinch " + dir + " " + mode + " -> " + (commit ? "Commit" : "Cancel") + " (progress " + seen.toFixed(3) + " guard " + need
            + ", shown " + shown.toFixed(3) + ", speed " + speed.toFixed(2) + "/s " + (fast ? "fast" : "slow") + ")");
    }
    function call(method, args) {
        launchpad.method = method;
        launchpad.arguments = args;
        launchpad.call();
    }
    DBusCall {
        id: launchpad
        service: "org.skeuopear.macdock"; path: "/Launchpad"
        dbusInterface: "org.skeuopear.macdock.Launchpad"; method: "SetProgress"
        onFailed: root.log("Launchpad " + method + " failed (Dock not running?)")
    }
    PinchGestureHandler {
        id: pinchInHandler
        direction: PinchGestureHandler.Contracting; fingerCount: 4
        onProgressChanged: root.pinchMove("in", progress)
        onActivated: root.pinchEnd("in", true)
        onCancelled: root.pinchEnd("in", false)
    }
    PinchGestureHandler {
        id: pinchOutHandler
        direction: PinchGestureHandler.Expanding; fingerCount: 4
        onProgressChanged: root.pinchMove("out", progress)
        onActivated: root.pinchEnd("out", true)
        onCancelled: root.pinchEnd("out", false)
    }
    Component.onCompleted: log("loaded; rows=" + Workspace.desktopGridHeight + " enabled=" + enabled())
}
