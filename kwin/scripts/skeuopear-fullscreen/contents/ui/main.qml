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
    title bar while full screen. Log lines start "skeuopear-fullscreen:".
*/
import QtQuick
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

    Component.onCompleted: log("loaded")
}
