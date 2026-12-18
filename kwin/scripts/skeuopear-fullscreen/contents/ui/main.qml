/*
    Skeuopear Full Screen (SPACES1 2026-12-18) — KWin QML script, no C++.
    SPDX-License-Identifier: GPL-3.0-or-later

    Green title-bar button = full screen, as on the Mac (SK1 sozinho.3; user 2026-12-18). KDecoration3 cannot ask KWin
    for full screen and KWin's [Windows] MaximizeButtonLeftClickCommand has no full-screen value, so the Skeuopear frame
    plugin (frame/src/button.cpp) invokes this script's shortcut "Skeuopear Full Screen: green button" over D-Bus
    (kglobalaccel, asynchronous) on a plain left click of the green button. The shortcut has no keys: it acts on the window
    under the pointer (the click was on that window's button), the active window if none. If this script is not loaded the
    frame falls back to KWin's maximise. Option(Alt)-click on green and a double click on the title bar = maximise.
    Meta+Ctrl+F (the Mac's Ctrl+Cmd+F) = full screen on/off for the active window: the way out for windows that have no
    title bar while full screen.

    Own Space (D4/full, R1C/mesas-quantas, user: "each full-screen app gets its own Space"): when a normal window goes full
    screen (green button, F11, the app itself) a desktop is created right after the one it was on, named after the app,
    and KWin switches to it; while the switch slides (stock slide effect) the window is kept on all desktops, so it stays
    put and grows (skeuopear_zoom) while the desktop slides away, then it is moved onto its Space. Leaving full screen (or
    closing the window) slides back to the desktop it came from and removes the Space. Our Spaces end their name with
    U+200B (invisible): at start-up any such desktop with no full-screen window left (KWin restart, logout while full
    screen) is removed. Everything else stays one desktop (kwinrc [Desktops] Rows=1, Number from the user).
    Log lines start "skeuopear-fullscreen:".
*/
import QtQuick
import QtCore
import org.kde.kwin

Item {
    id: root

    function log(s) { console.info("skeuopear-fullscreen: " + s); }

    function toggle(w, why) {
        if (!w || !w.fullScreenable) { log(why + ": no window that can go full screen"); return; }
        const on = !w.fullScreen;
        w.fullScreen = on; // applied asynchronously (Wayland configure), read fullScreenChanged for the result
        log(why + ": " + w.caption + " -> full screen " + (on ? "on" : "off") + " requested");
    }

    function underPointer() {
        const hit = Workspace.windowAt(Workspace.cursorPos, 1);
        return hit.length > 0 ? hit[0] : Workspace.activeWindow;
    }

    ShortcutHandler {
        name: "Skeuopear Full Screen: green button"
        text: "Skeuopear: full screen the window under the pointer (green title-bar button)"
        sequence: ""
        onActivated: root.toggle(root.underPointer(), "green button")
    }

    ShortcutHandler {
        name: "Skeuopear Full Screen: toggle"
        text: "Skeuopear: full screen on/off"
        sequence: "Meta+Ctrl+F"
        onActivated: root.toggle(Workspace.activeWindow, "Meta+Ctrl+F")
    }

    // ---- own Space ----
    readonly property string mark: "\u200B"
    property var spaces: ({})   // window.internalId -> { space: desktop id, origin: desktop id }

    function eligible(w) {
        return w && w.normalWindow && !w.skipTaskbar && !w.transient && !w.specialWindow;
    }
    function desktopById(id) {
        const ds = Workspace.desktops;
        for (let i = 0; i < ds.length; i++) if (ds[i].id === id) return ds[i];
        return null;
    }
    function indexOf(d) {
        const ds = Workspace.desktops;
        for (let i = 0; i < ds.length; i++) if (ds[i].id === d.id) return i;
        return -1;
    }
    function appName(w) {
        const c = String(w.caption || w.resourceClass || "Full screen");
        const parts = c.split(/ [\u2014\u2013-] /);
        return parts[parts.length - 1].trim().slice(0, 40) || c.slice(0, 40);
    }
    // the stock slide runs animationTime(500 ms)-ish; settle after it (scaled by the global speed) before pinning the window
    function settleMs() {
        anim.sync();
        const f = Number(anim.value("AnimationDurationFactor", 1));
        return Math.max(200, Math.min(3000, Math.round(900 * (isFinite(f) && f > 0 ? f : 1))));
    }
    Settings { id: anim; category: "KDE"; location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/kdeglobals" }

    // pending "pin this window to that desktop" steps, run by one timer
    property var pins: []
    Timer { id: pinTimer; repeat: false; onTriggered: root.runPins() }
    function later(fn) { pins.push(fn); pinTimer.interval = settleMs(); pinTimer.restart(); }
    function runPins() { const p = pins; pins = []; for (let i = 0; i < p.length; i++) { try { p[i](); } catch (e) { log("pin failed: " + e); } } }

    function enter(w) {
        if (!eligible(w) || spaces[String(w.internalId)]) return;
        const origin = (w.desktops && w.desktops.length === 1) ? w.desktops[0] : Workspace.currentDesktop;
        const at = indexOf(origin) + 1;
        Workspace.createDesktop(at, appName(w) + mark);
        const space = Workspace.desktops[at];
        if (!space) { log("enter: no desktop created for " + w.caption); return; }
        spaces[String(w.internalId)] = { space: space.id, origin: origin.id };
        w.onAllDesktops = true;              // stays put while the old desktop slides away
        Workspace.currentDesktop = space;
        later(function () { if (w.fullScreen && desktopById(space.id)) w.desktops = [space]; });
        log("enter: " + w.caption + " -> own Space " + (at + 1) + " of " + Workspace.desktops.length);
    }

    function leave(w, closing) {
        const rec = spaces[String(w.internalId)];
        if (!rec) return;
        delete spaces[String(w.internalId)];
        const space = desktopById(rec.space);
        const origin = desktopById(rec.origin) || Workspace.desktops[0];
        if (!closing) w.onAllDesktops = true;   // stays put while its Space slides away
        if (space && Workspace.currentDesktop.id === space.id) Workspace.currentDesktop = origin;
        later(function () {
            if (!closing && !w.fullScreen) w.desktops = [origin];
            const sp = desktopById(rec.space);
            if (sp && Workspace.desktops.length > 1) Workspace.removeDesktop(sp);
        });
        log("leave: " + (closing ? "closed " : "") + w.caption + " -> back to desktop " + (indexOf(origin) + 1));
    }

    function watch(w) {
        if (!eligible(w)) return;
        w.fullScreenChanged.connect(function () { if (w.fullScreen) root.enter(w); else root.leave(w, false); });
    }

    // a Space of ours with no full-screen window left on it (KWin restarted, logout while full screen) -> removed
    function cleanup() {
        const ds = Workspace.desktops.slice();
        const wins = Workspace.stackingOrder;
        for (let i = 0; i < ds.length; i++) {
            const d = ds[i];
            if (!String(d.name).endsWith(mark) || Workspace.desktops.length < 2) continue;
            const used = wins.some(function (w) { return w.fullScreen && !w.onAllDesktops && w.desktops.some(function (x) { return x.id === d.id; }); });
            if (used) continue;
            if (Workspace.currentDesktop.id === d.id) Workspace.currentDesktop = Workspace.desktops[Math.max(0, i - 1)];
            Workspace.removeDesktop(d);
            log("cleanup: removed stale Space " + d.name);
        }
    }

    Connections {
        target: Workspace
        function onWindowAdded(w) { root.watch(w); if (w.fullScreen && root.eligible(w)) root.enter(w); }
        function onWindowRemoved(w) { if (root.spaces[String(w.internalId)]) root.leave(w, true); }
    }

    Component.onCompleted: {
        cleanup();
        const wins = Workspace.stackingOrder;
        for (let i = 0; i < wins.length; i++) watch(wins[i]);
        log("loaded");
    }
}
