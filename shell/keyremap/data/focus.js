// SPDX-License-Identifier: GPL-3.0-or-later
// Loaded by skeuopear-keys through org.kde.KWin /Scripting loadScript (and unloaded when it stops). Tells the daemon
// which app has the keyboard focus, as its desktop-file id ("org.kde.konsole", "org.kde.dolphin", "brave-browser"),
// so ⌘C can be Ctrl+C in a browser and Ctrl+Shift+C in a terminal. "" = no window or no desktop file.
function reportFocus() {
    const window = workspace.activeWindow;
    const id = (window && window.desktopFileName) ? window.desktopFileName : "";
    callDBus("org.skeuopear.Keys", "/Keys", "org.skeuopear.Keys", "setFocus", id);
}

workspace.windowActivated.connect(reportFocus);
reportFocus();
