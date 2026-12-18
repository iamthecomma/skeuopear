/*
    The full-screen Launchpad (from fedora-mac-desktop, launchpad/):

    * the desktop picture, blurred and darkened, behind pages of icons (7 x 5; 8 x 5 on a wide
      screen), page dots at the bottom, a search field at the top;
    * pages slide with a two-finger swipe, the mouse wheel, the arrow keys, a drag on the
      background or a click on a dot;
    * press and hold an icon (or just drag it) and the icons jiggle: drag to rearrange, to the
      screen's edge to change page, onto another app to make a folder; the close box takes an
      app out of Launchpad (the background's menu brings it back);
    * a folder opens on a band below its row, pushing the rows under it down; its name is edited
      by clicking it; drag an app out of the panel to take it out of the folder.

    Motion follows the shared animation standard (Motion.qml) and the Mojave recording (v1 2:11-2:39):
    pages sweep 240-320 ms (a cubic that starts at the fingers' speed), a folder zooms out of its icon
    260 ms in / 230 ms out (FolderPanel.qml), opening and closing have their own curves (see the stage's
    transitions): ~250-270 ms (icons fade in from 115 %, D4 A). Everything that moves is a render-thread animator (Opacity/Scale/X/Y/Rotation):
    no layout and no GUI-thread work per frame except the pointer's own position while dragging.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Effects
import QtCore

import org.kde.kirigami as Kirigami

import "layout.js" as Layout

Window {
    id: window

    // Every Behavior here, in FolderPanel and in TileArt is `enabled: window.visible && …`: an Animator (Opacity/X/Y/
    // Scale…) started while this window is hidden never finishes (its render thread draws nothing), and a running
    // animation keeps the app's animation driver ticking, so the visible Dock re-rendered every frame forever (~47/s,
    // ~15 % of the 2015's GPU, DOCK1 2026-12-18, Qt 6.12). Keep the guard on any new Behavior/Animator here.

    // the apps and their arrangement (the old widget's main.qml), fed by the Dock program (`host`)
    readonly property LaunchpadState launchpad: LaunchpadState { window: window }

    color: "transparent"

    // ---- skin ----
    // pack D5: no table or felt scene; the icons fade in from slightly larger (D4 A, user 2026-12-18). A skin folder may bring its own
    // close box and folder band (src/skinoverlay.h "art"); without them both are drawn here.
    readonly property string closeBoxArt: host.art("closeBox")
    readonly property string bandTexture: host.art("folderBand")
    flags: Qt.FramelessWindowHint
    title: "Launchpad"

    // Plasma's i18n is not here (plain Qt Quick in the Dock): the English strings, with %1 filled in
    function i18n(text: string, ...args): string {
        return args.reduce((s, a, i) => s.replace("%" + (i + 1), a), text);
    }
    function i18np(one: string, many: string, n: int): string {
        return (n === 1 ? one : many).replace("%1", n);
    }

    // the window itself is shown/hidden by the Dock program (layer-shell surface, all keys while open)
    function toggle(): void {
        host.setShown(true);
    }

    Connections {
        target: host
        function onToggleRequested(): void { window.launchpad.toggle(); }
        // the pinch (LPAD1, KWin script skeuopear-overview-gesture): follows the fingers, settles on release
        function onProgressRequested(amount: real): void {
            if (!window.following && !window.visible) {
                window.launchpad.takeAddRequests();
                window.launchpad.refreshPages();
            }
            window.follow(amount);
        }
        function onGestureEnded(commit: bool): void { window.endFollow(commit); }
    }

    // keys: the search field has the focus (or a folder's name field while it is renamed); Escape backs out
    Shortcut {
        sequences: [StandardKey.Cancel]
        onActivated: window.escapePressed()
    }

    // ---- geometry ----
    readonly property int columns: width > 0 && width / height > 1.7 ? 8 : 7
    readonly property int rows: 5
    readonly property int perPage: columns * rows
    // the area the grid lives in: the whole screen
    readonly property int insetX: 0
    readonly property int insetTop: 0
    readonly property int insetBottom: 0
    readonly property real areaW: width - 2 * insetX
    readonly property real areaH: height - insetTop - insetBottom
    readonly property real gridTop: insetTop + Math.round(areaH * 0.12)
    readonly property real gridBottom: height - insetBottom - Math.round(areaH * 0.14)
    readonly property real sideMargin: insetX + Math.round(areaW * 0.085)
    readonly property real cellW: (width - 2 * sideMargin) / columns
    readonly property real cellH: (gridBottom - gridTop) / rows
    readonly property int iconSize: Math.round(Math.min(cellW * 0.52, cellH * 0.6))
    readonly property real iconTop: Math.round((cellH - iconSize - labelHeight - 6) / 2)
    readonly property int labelHeight: 18

    // ---- state ----
    property int currentPage: 0
    property bool editing: false
    property bool closing: false
    property string openFolder: ""          // folder key of the open folder
    property bool folderShown: false        // its panel is open (false while it closes)
    property real swipeOffset: 0
    property bool swiping: false

    // the arrangement drawn: launchpad.pages, or a preview while something is dragged
    property var shownPages: launchpad.pages
    property var slots: ({})                // entry key -> {page, index}
    property var entries: ({})              // entry key -> entry

    // drag state
    property string dragKey: ""             // entry key on the grid ("a:<id>")
    property string dragFromFolder: ""      // folder key while an app is dragged out of a folder
    property string dragId: ""              // the dragged app's id
    property var dragBase: null             // arrangement at drag start
    property point dragPos: Qt.point(0, 0)
    property point grabOffset: Qt.point(0, 0)
    // the dropped icon flying to its place (or into a folder) before the real tile shows again
    property string dropKey: ""
    property bool dropping: false
    property string dropCellId: ""      // the app landing in the open folder's panel
    // tiles made while Launchpad is open (a new folder) appear with a short zoom; those built at start or
    // while it is closed are simply there
    readonly property bool tilesLive: visible && stage.shown
    property int dragIndex: -1
    property string mergeCandidate: ""
    property int pendingIndex: -1       // the place under the pointer the others make room for once it rests
    property string mergeTarget: ""
    readonly property bool busy: dragId !== ""
    readonly property int pageCount: Math.max(1, shownPages.length + (busy && shownPages[shownPages.length - 1].length > 0 ? 1 : 0))

    readonly property bool searching: searchInput.text.length > 0
    readonly property var searchResults: {
        const q = searchInput.text.trim().toLowerCase();
        if (!q) {
            return [];
        }
        const hidden = launchpad.hiddenApps;
        const starts = [], contains = [];
        for (const a of launchpad.apps) {
            if (hidden.indexOf(a.id) >= 0) {
                continue;
            }
            const n = a.name.toLowerCase();
            if (n.startsWith(q) || n.split(/\s+/).some(w => w.startsWith(q))) {
                starts.push(a);
            } else if (n.indexOf(q) >= 0) {
                contains.push(a);
            }
        }
        return starts.concat(contains).slice(0, perPage);
    }

    onShownPagesChanged: syncTiles()
    onPerPageChanged: {
        if (visible) {
            launchpad.refreshPages();
        }
    }

    // ---- opening and closing ----

    // Reduce Motion (MOTION1, pack D4/alone.4): skeuopearrc [Motion] ReduceMotion, read at every opening (so it is live;
    // the user's ~/.config wins over /etc/xdg, as in KConfig). On: the icons only fade (no 115 % zoom), 150 ms.
    property bool reduceMotion: false
    Settings { id: motionCfg; category: "Motion" }
    function readReduceMotion(): bool {
        const dirs = StandardPaths.standardLocations(StandardPaths.GenericConfigLocation);
        for (let i = 0; i < dirs.length; i++) {
            motionCfg.location = dirs[i].toString().replace(/\/$/, "") + "/skeuopearrc";
            motionCfg.sync();
            const v = motionCfg.value("ReduceMotion", undefined);
            if (v !== undefined && v !== null && String(v) !== "")
                return String(v).toLowerCase() === "true";
        }
        return false;
    }

    function open(): void {
        if (following) {           // the shortcut/Dock/toggle during a pinch: finish it open
            finishFollow(1);
            return;
        }
        if (!visible) reduceMotion = readReduceMotion();
        if (dumpPositions) console.info("launchpad-dump open visible", visible, "apps", launchpad.apps.length, "reduceMotion", reduceMotion);
        closeTimer.stop();          // reopened while still closing: keep it open
        closing = false;
        editing = false;
        openFolder = "";
        folderShown = false;
        searchInput.text = "";
        currentPage = Math.min(currentPage, Math.max(0, launchpad.pages.length - 1));
        stage.shown = false;
        updateWallpaper();
        if (!visible) {
            stage.still = true;
            zoomPending = true;
            toggle();
            if (primed) {
                // everything has been drawn once: nothing can hold the first frames up, start at once
                startZoom();
            }
        } else {
            shownAt = Date.now();
            stage.shown = true;     // reopened while closing: zoom back from where it is
        }
        searchFocus();
        if (zoomPending) {
            showTimer.interval = primed ? 120 : 400;
            showTimer.restart();    // fallback, if no frame is reported
        }
    }

    // The very first opening after the shell starts waits for the window's first frames (below); every
    // later one starts at once: Animators begin with the first frame the window draws.
    //
    // The very first opening after the shell starts is different: the first frame that draws the tiles uploads
    // their ~75 icon textures and presents a new surface, ~60 ms for one frame on the HD 4000. Content that is
    // not visible is not drawn, so that frame used to fall inside the zoom's first 100 ms and the zoom jumped.
    // `primed` is false until one frame has drawn everything at 2% opacity (Qt draws nothing below ~1%); the zoom
    // starts after that frame, so the cost is a slightly later start instead of a jump. Windows cannot be
    // drawn earlier without showing a blurred desktop (a hidden pre-open was tried: see status/P4.md).
    property bool zoomPending: false
    property bool primed: false
    readonly property real idleOpacity: zoomPending && !primed ? 0.005 : 0
    function startZoom(): void {
        if (dumpPositions) console.info("launchpad-dump startZoom visible", visible, "primed", primed);
        zoomPending = false;
        primed = true;
        stage.still = false;
        showTimer.stop();
        shownAt = Date.now();
        stage.shown = true;
    }
    onFrameSwapped: {
        if (following) {
            primed = true;          // a pinch's first frame drew everything (at its own opacity)
        }
        if (zoomPending) {
            startZoom();
        }
    }

    function searchFocus(): void {
        searchInput.forceActiveFocus();
    }

    // one frame after the window is up, or the zoom has nothing to animate from

    function dismiss(): void {
        if (following) {           // a click, Escape or the toggle during a pinch: finish it closed
            finishFollow(0);
            return;
        }
        if (!visible || closing) {
            return;
        }
        finishEditing();
        closing = true;
        stage.shown = false;
        closeTimer.restart();
    }

    function closeFinished(): void {
        if (closing && !stage.shown) {
            closeTimer.stop();
            closing = false;
            if (visible) {
                host.setShown(false);
            }
        }
    }

    function launch(id: string): void {
        launchpad.launch(id);
        dismiss();
    }

    function finishEditing(): void {
        if (dragId) {
            cancelDrag();
        }
        editing = false;
    }

    // ---- following a pinch (LPAD1) ----
    // The thumb-and-three-finger pinch (KWin script skeuopear-overview-gesture) drives Launchpad through the Dock's D-Bus
    // SetProgress(0..1) / Commit() / Cancel() (src/launchpadhost.h). While it runs, `following` is true: the six animated
    // properties (backdrop, mid blur, sharp picture, dim, content opacity and scale) are bound to `progress` instead of
    // running their timed Animators, and each one has the value its timed animation has at time progress x the whole
    // opening (270 ms; or, for a spread that closes Launchpad, the closing's 250 ms played from its end): the same
    // curves, so a pinch that stops half way shows the timed opening's middle frame. On release the rest plays as one
    // linear run of `progress` over the remaining share of that time (so the curves are kept), to 1 (open) or 0 (closed).
    // `progress` is how open Launchpad is (0 closed .. 1 open), whichever way the pinch goes.
    property bool following: false
    property bool followClosing: false      // the pinch started with Launchpad open: the closing's curves
    property real progress: 0
    // a pinch that arrived while the last one was still settling (or during a timed close) is ignored to its end:
    // its Commit/Cancel must not turn the settling one round (KWin starts a new pinch when the fingers cross scale 1)
    property bool gestureIgnored: false
    property real shownAt: 0                // when the last timed opening started: its Animators must end before a spread
    readonly property int openTotal: 270    // the longest opening part (dim layer); content 250 (Reduce Motion 150)
    readonly property int closeTotal: 250   // the longest closing part (content scale)

    function inQuad(t: real): real { return t * t; }
    function outQuad(t: real): real { return 1 - (1 - t) * (1 - t); }
    function inOutQuad(t: real): real { return t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t); }
    function inCubic(t: real): real { return t * t * t; }
    function outCubic(t: real): real { return 1 - (1 - t) * (1 - t) * (1 - t); }
    // share (0..1) of a part lasting `ms` that has run at this progress; all parts start together, as the Animators do
    function openPart(ms: real): real { return Math.max(0, Math.min(1, progress * openTotal / ms)); }
    function closePart(ms: real): real { return Math.max(0, Math.min(1, (1 - progress) * closeTotal / ms)); }
    // the six values, as the timed Animators below draw them (durations and easings copied from there)
    readonly property real fBackdrop: followClosing ? 1 - inQuad(closePart(190)) : inOutQuad(openPart(200))
    readonly property real fMidBlur: followClosing ? outQuad(closePart(150)) : 1 - inQuad(openPart(260))
    readonly property real fSharp: followClosing ? inQuad(closePart(200)) : 1 - inOutQuad(openPart(150))
    readonly property real fDim: 0.25 * (followClosing ? 1 - inOutQuad(closePart(230)) : inOutQuad(openPart(270)))
    readonly property real fContentOpacity: followClosing ? 1 - inQuad(closePart(190)) : outCubic(openPart(content.fadeDuration))
    readonly property real fContentScale: followClosing
        ? 1 + (content.fadeFrom - 1) * inCubic(closePart(content.fadeDuration))
        : content.fadeFrom + (1 - content.fadeFrom) * outCubic(openPart(content.fadeDuration))

    // a pinch moved: `amount` = how far it went towards its goal (0..1)
    function follow(amount: real): void {
        amount = Math.max(0, Math.min(1, amount));
        if (followFinish.running) {
            gestureIgnored = true;  // the last pinch is still settling: this one waits for the next
            return;
        }
        gestureIgnored = false;
        if (!following) {
            if (!visible) {
                // opening: open()'s reset, without its timed zoom
                reduceMotion = readReduceMotion();
                closeTimer.stop();
                closing = false;
                editing = false;
                openFolder = "";
                folderShown = false;
                searchInput.text = "";
                currentPage = Math.min(currentPage, Math.max(0, launchpad.pages.length - 1));
                updateWallpaper();
                followClosing = false;
                progress = 0;
                following = true;   // before stage.shown and the show: the Behaviors are already off
                zoomPending = false;
                stage.still = false;
                stage.shown = true;
                toggle();
                searchFocus();
            } else if (!closing && stage.shown && Date.now() - shownAt > openTotal + 30) {
                // closing it with a spread
                finishEditing();
                followClosing = true;
                progress = 1;
                following = true;
            } else {
                gestureIgnored = true;  // in the middle of a timed opening or close: let it end
                return;
            }
        }
        progress = followClosing ? 1 - amount : amount;
        if (dumpPositions) console.info("launchpad-dump follow amount", amount.toFixed(3), "progress", progress.toFixed(3),
                                        "closing", followClosing, "content", fContentOpacity.toFixed(3), fContentScale.toFixed(3),
                                        "backdrop", fBackdrop.toFixed(3), "dim", fDim.toFixed(3));
    }

    // the pinch was released: `commit` = it went far enough (open it, or close it), else back to where it started
    function endFollow(commit: bool): void {
        if (gestureIgnored || !following) {
            gestureIgnored = false;
            return;
        }
        finishFollow(followClosing === commit ? 0 : 1);
    }

    function finishFollow(target: real): void {
        followFinish.stop();
        followFinish.to = target;
        followFinish.duration = Math.max(1, Math.round(Math.abs(target - progress) * (followClosing ? closeTotal : openTotal)));
        closing = target === 0;
        if (dumpPositions) console.info("launchpad-dump finishFollow from", progress.toFixed(3), "to", target, "ms", followFinish.duration);
        followFinish.start();
    }

    function followFinished(): void {
        // stop() of a run that is being restarted (finishFollow) also lands here: only a run that reached its end counts
        if (!following || followFinish.running || Math.abs(progress - followFinish.to) > 1e-6) {
            return;
        }
        const open = progress >= 1;
        // the timed state that has the same values, then the bindings leave `progress` (nothing changes on screen)
        stage.shown = open;
        following = false;
        followClosing = false;
        closing = false;
        if (dumpPositions) console.info("launchpad-dump followFinished open", open);
        if (!open && visible) {
            host.setShown(false);
        }
    }

    // test evidence (MACDOCK_DUMP=1 only): what each frame is about to draw, on the GUI thread right before the scene
    // graph sync (LPAD2: frame-by-frame progress against the recorded fingers)
    onAfterAnimating: if (dumpPositions && visible) console.info("launchpad-frame", Date.now(), progress.toFixed(4), following ? 1 : 0,
                                                                 stage.shown ? 1 : 0, content.opacity.toFixed(3), content.scale.toFixed(4))

    NumberAnimation {
        id: followFinish
        target: window
        property: "progress"
        easing.type: Easing.Linear
        onStopped: window.followFinished()
    }

    function escapePressed(): void {
        if (openFolder) {
            closeFolder();
        } else if (editing) {
            finishEditing();
        } else if (searching) {
            searchInput.text = "";
        } else {
            dismiss();
        }
    }

    onActiveChanged: {
        if (!active && visible && !closing && !contextMenu.opened) {
            dismiss();
        }
    }

    onVisibleChanged: {
        if (!visible) {
            finishEditing();
            openFolder = "";
            folderShown = false;
        }
    }

    // ---- the desktop picture ----

    function updateWallpaper(): void {
        const url = launchpad.wallpaperUrl();
        if (String(wallpaperImage.source) !== url) {
            wallpaperImage.source = url;
        }
    }

    Component.onCompleted: {
        // the picture is decoded before the first opening, not during its first frames
        wallpaperTimer.start();
    }

    // ---- tiles ----

    function syncTiles(): void {
        const s = {}, e = {}, old = entries;
        shownPages.forEach((page, p) => page.forEach((entry, i) => {
            const k = Layout.entryKey(entry);
            s[k] = { page: p, index: i };
            const prev = old[k];
            e[k] = prev && (entry.kind === "app" || (prev.name === entry.name
                && prev.items.join("\n") === entry.items.join("\n"))) ? prev : entry;
        }));
        // keep the delegates of entries that stay, so they slide instead of reappearing
        for (let i = tileModel.count - 1; i >= 0; --i) {
            if (!(tileModel.get(i).key in s)) {
                tileModel.remove(i);
            }
        }
        const have = new Set();
        for (let i = 0; i < tileModel.count; ++i) {
            have.add(tileModel.get(i).key);
        }
        entries = e;
        slots = s;
        for (const k in s) {
            if (!have.has(k)) {
                tileModel.append({ key: k });
            }
        }
    }

    function slotX(page: int, index: int): real {
        return page * width + sideMargin + (index % columns) * cellW;
    }
    function slotY(index: int): real {
        return gridTop + Math.floor(index / columns) * cellH;
    }

    // ---- pages ----

    // How long the page slide takes and its curve. The curve is a cubic Hermite (a cubic Bezier with the control points
    // 1/3 and 2/3 in time): it starts at slideM0 x (distance / duration) and ends at rest. A key, a dot or a wheel notch
    // uses slideM0 = 3 (= OutCubic, 240 ms); after a swipe slideM0 makes the first speed equal the fingers' own speed.
    property int sweepMs: Motion.sweepDuration
    property var sweepCurve: [1 / 3, 1, 2 / 3, 1, 1, 1]

    // The running slide, kept so that its position can be worked out at any moment (the animator moves the page on
    // the render thread and the page's x seen from here is stale until it ends): x(t) = x0 + (x1 - x0) * H(t / ms)
    property real slideX0: 0
    property real slideX1: 0
    property double slideT0: 0
    property real slideM0: 3

    function slideValue(u: real): real {
        const m = slideM0;
        return m * (u * u * u - 2 * u * u + u) + (-2 * u * u * u + 3 * u * u);
    }

    // where the pages layer is now (x), whether it rests, follows the fingers or is on its way
    function pagesX(): real {
        if (!swiping && swipeOffset === 0 && Date.now() - slideT0 < sweepMs + 30) {
            const u = Math.max(0, Math.min(1, (Date.now() - slideT0) / sweepMs));
            return slideX0 + (slideX1 - slideX0) * slideValue(u);
        }
        return -currentPage * width + swipeOffset;
    }

    property bool slideActive: false
    readonly property real restX: -currentPage * width + swipeOffset
    onRestXChanged: placePages()
    function placePages(): void {
        if (!slideActive && pagesLayer) {
            pagesLayer.x = restX;
        }
    }

    function startSlide(target: int, fromX: real, v: real, ms: int, m0: real): void {
        sweepMs = ms;
        slideM0 = m0;
        sweepCurve = [1 / 3, m0 / 3, 2 / 3, 1, 1, 1];
        slideX0 = fromX;
        slideX1 = -target * width;
        slideT0 = Date.now();
        slideActive = true;
        currentPage = target;
        swipeOffset = 0;
        pagesLayer.x = fromX;
        slideAnim.stop();
        slideAnim.from = fromX;
        slideAnim.to = slideX1;
        slideAnim.start();
        slideSafety.interval = ms + 80;
        slideSafety.restart();
    }

    function goToPage(p: int): void {
        const target = Math.max(0, Math.min(p, pageCount - 1));
        startSlide(target, pagesX(), 0, Motion.sweepDuration, 3);
    }

    // a new swipe (or a press) while a slide is still running takes the page over where it is, with no jump
    function grabSlide(): void {
        if (swiping) {
            return;
        }
        const x = pagesX();
        slideT0 = 0;
        slideAnim.stop();
        slideActive = false;
        swiping = true;
        pagesLayer.x = x;
        swipeOffset = x + currentPage * width;
    }

    // ---- turning pages with the fingers (two-finger swipe on the touchpad, drag with the mouse) ----
    //
    // The page follows the fingers 1:1 (swipeOffset). On letting go the page turns if the swipe was a flick
    // (fast enough, whatever the distance) or went a third of the screen; otherwise it falls back. The slide
    // then continues at the speed the fingers had: the animation's first speed is chosen to equal theirs.
    // Mojave turns the page for a short flick or about a third of the width.
    readonly property real flickSpeed: width * 0.9          // px/s of the page: faster = a flick
    readonly property real turnDistance: width / 3
    property var swipeTrail: []                              // [[ms, dx], ...] the last ~150 ms of movement

    function trail(dx: real): void {
        const now = Date.now();
        const list = swipeTrail.filter(s => now - s[0] < 300);
        list.push([now, dx]);
        swipeTrail = list;
    }

    // the page's speed in px/s (+ = to the right) over the last 120 ms of movement; 0 if the fingers had
    // already stopped (the last movement is older than 160 ms)
    function swipeSpeed(): real {
        const n = swipeTrail.length;
        if (n === 0 || Date.now() - swipeTrail[n - 1][0] > 160) {
            return 0;
        }
        const last = swipeTrail[n - 1][0];
        let sum = 0, first = last;
        for (const s of swipeTrail) {
            if (last - s[0] <= 120) {
                sum += s[1];
                first = Math.min(first, s[0]);
            }
        }
        // each sample stands for one frame of movement: the first one's frame is part of the span too
        return sum / ((last - first + 16) / 1000);
    }

    function snapSwipe(): void {
        swiping = false;
        const v = swipeSpeed();
        const off = swipeOffset;
        let step = 0;
        if (Math.abs(v) > flickSpeed && Math.abs(off) > 16 && (v < 0) === (off < 0)) {
            step = v < 0 ? 1 : -1;
        } else if (off < -turnDistance) {
            step = 1;
        } else if (off > turnDistance) {
            step = -1;
        }
        const target = Math.max(0, Math.min(currentPage + step, pageCount - 1));
        // The slide starts where the page is, at the speed the fingers had (v) and ends at rest. Duration: the time a
        // decelerating slide needs at that speed (2.2 x distance / speed), kept between 240 and 320 ms; the first speed is
        // then v itself (the Hermite's m0 = v x duration / distance, at most 3 = OutCubic, never negative).
        const fromX = -currentPage * width + off;
        const dist = -target * width - fromX;
        const speed = dist !== 0 ? v * Math.sign(dist) : 0;
        const ms = Math.round(Math.max(240, Math.min(320, speed > 1 ? 2200 * Math.abs(dist) / speed : 320)));
        const m0 = Math.abs(dist) > 0 ? Math.max(0, Math.min(3, speed * ms / 1000 / Math.abs(dist))) : 3;
        startSlide(target, fromX, v, ms, m0);
    }

    // the touchpad's scroll settings (kcminputrc, through LaunchpadFx): how much the fingers' movement was scaled
    property var touchpad: ({ gain: 1, natural: false, naturalSet: false })
    function readTouchpad(): void {
        const s = host.touchpadSettings();
        const f = s && s.scrollFactor > 0 ? s.scrollFactor : 1;
        touchpad = { gain: Math.max(1, Math.min(4, 1 / f)), natural: !!(s && s.natural), naturalSet: !!(s && s.naturalSet) };
    }

    property real wheelAccum: 0
    property double lastWheelPage: 0

    function wheel(event: var): void {
        if (searching || openFolder) {
            return;
        }
        // Smooth scrolling (touchpad) arrives as pixelDelta; some sources send it only as angleDelta
        // (-12 per pixel) in fractions of a wheel notch, and a notch is always 120.
        let px = event.pixelDelta.x, py = event.pixelDelta.y;
        if (px === 0 && py === 0 && (event.angleDelta.x % 120 !== 0 || event.angleDelta.y % 120 !== 0)) {
            px = -event.angleDelta.x / 12;
            py = -event.angleDelta.y / 12;
        }
        if (px !== 0 || py !== 0) {
            // touchpad: the page follows the fingers sideways
            if (Math.abs(px) >= Math.abs(py)) {
                // the deltas are the scroll direction: with "natural" scrolling they follow the fingers, without it
                // they are the other way round; and the touchpad's scroll speed setting (0.5 here) shrinks them
                if (!swiping) {
                    readTouchpad();
                    grabSlide();
                }
                const natural = touchpad.naturalSet ? touchpad.natural : event.inverted;
                const d = px * (natural ? 1 : -1) * touchpad.gain;
                swiping = true;
                const atEnd = (currentPage === 0 && swipeOffset + d > 0)
                    || (currentPage === pageCount - 1 && swipeOffset + d < 0);
                const moved = atEnd ? d * 0.3 : d;       // rubber band at the ends
                swipeOffset += moved;
                trail(d);
                if (event.phase === Qt.ScrollEnd) {
                    swipeEnd.stop();
                    snapSwipe();
                } else {
                    // the swipe has ended when no event comes for about two and a half intervals of this touchpad
                    const n = Math.min(swipeTrail.length, 6);
                    const dt = n > 1 ? (swipeTrail[swipeTrail.length - 1][0] - swipeTrail[swipeTrail.length - n][0]) / (n - 1) : 16;
                    swipeEnd.interval = Math.round(Math.max(30, Math.min(45, 2.5 * dt)));
                    swipeEnd.restart();
                }
            }
            return;
        }
        // mouse wheel: one page per notch, either direction
        const d = Math.abs(event.angleDelta.x) > Math.abs(event.angleDelta.y) ? event.angleDelta.x : event.angleDelta.y;
        wheelAccum += d;
        if (Math.abs(wheelAccum) >= 120 && Date.now() - lastWheelPage > 250) {
            goToPage(currentPage + (wheelAccum < 0 ? 1 : -1));
            lastWheelPage = Date.now();
            wheelAccum = 0;
        }
    }

    // ---- dragging ----

    function beginDrag(key: string, id: string, fromFolder: string, pos: point, grab: point): void {
        editing = true;
        dragKey = key;
        dragId = id;
        dragFromFolder = fromFolder;
        dragBase = Layout.clone(launchpad.pages);
        dragPos = pos;
        grabOffset = grab;
        dragIndex = -1;
        mergeCandidate = "";
        mergeTarget = "";
        if (dropping) {
            flyDown.stop();
            dropLanded();
        }
        dragProxy.keep = null;
        dragProxy.scale = 1;
        dragProxy.opacity = 1;
        // the drop's XAnimator/YAnimator write their end value into x/y, which breaks the binding to the pointer:
        // without this the carried icon of every drag after the first stayed where the last one landed
        dragProxy.x = Qt.binding(() => window.dragPos.x - window.grabOffset.x - (window.cellW - window.iconSize) / 2);
        dragProxy.y = Qt.binding(() => window.dragPos.y - window.grabOffset.y - window.iconTop);
        pickUp.restart();
    }

    function updateDrag(pos: point): void {
        dragPos = pos;
        if (overDockAt(pos)) {
            // over the Dock: on release a COPY goes there (KEEP1, user 2026-12-18 "placing them on the dock must not
            // change the launchpad position they occupy"): the grid goes back to how it was when the drag began, no
            // page turns at the screen edge the Dock sits on, an open folder keeps the app
            flipTimer.stop();
            reorderTimer.stop();
            mergeTimer.stop();
            pendingIndex = -1;
            mergeCandidate = "";
            mergeTarget = "";
            if (!dragFromFolder && dragBase) {
                dragIndex = -1;
                shownPages = dragBase;
            }
            return;
        }
        if (dragFromFolder) {
            // inside the open panel the app stays in its folder; outside, it comes out
            if (folderShown && folderPanel.contains(folderPanel.mapFromItem(stage, pos.x, pos.y))) {
                folderPanel.dragOver(pos);
                return;
            }
            leaveFolder();
        }
        // the screen's edges turn the page
        if (pos.x < 24) {
            if (!flipTimer.running || flipTimer.step !== -1) {
                flipTimer.step = -1;
                flipTimer.restart();
            }
        } else if (pos.x > width - 24) {
            if (!flipTimer.running || flipTimer.step !== 1) {
                flipTimer.step = 1;
                flipTimer.restart();
            }
        } else {
            flipTimer.stop();
        }
        hitTest(pos);
    }

    function hitTest(pos: point): void {
        // what counts is the middle of the icon being carried, not the pointer: grabbed near its edge, the icon sat
        // squarely on another while the pointer was still outside it, and the other slid away instead of a folder
        const c = Qt.point(pos.x - grabOffset.x + iconSize / 2, pos.y - grabOffset.y + iconSize / 2);
        const col = Math.max(0, Math.min(columns - 1, Math.floor((c.x - sideMargin) / cellW)));
        const row = Math.max(0, Math.min(rows - 1, Math.floor((c.y - gridTop) / cellH)));
        const index = row * columns + col;
        const page = shownPages[currentPage] || [];
        const under = page[index];
        const underKey = under ? Layout.entryKey(under) : "";
        const cx = sideMargin + col * cellW + cellW / 2, cy = gridTop + row * cellH + iconTop + iconSize / 2;
        // over another icon (all of it, not just its middle): that becomes the folder target. Once chosen it holds
        // until the carried icon is clearly off it, so a hand's wobble at the edge does not make the others move
        const reach = iconSize * (mergeCandidate && mergeCandidate === underKey ? 0.68 : 0.5);
        const over = Math.abs(c.x - cx) <= reach && Math.abs(c.y - cy) <= reach;
        if (under && underKey !== dragKey && over && dragKey.startsWith("a:")) {
            pendingIndex = -1;
            reorderTimer.stop();
            if (mergeCandidate !== underKey) {
                mergeCandidate = underKey;
                mergeTarget = "";
                mergeTimer.restart();
            }
            return;
        }
        mergeCandidate = "";
        mergeTarget = "";
        mergeTimer.stop();
        // in the gaps between icons: the app goes before or after the icon of this cell, by the side it is on. The
        // others make room only once it rests there (Launchpad waits too), so passing over gaps on the way to an
        // icon moves nothing
        const rest = page.filter(e => Layout.entryKey(e) !== dragKey);
        let to;
        if (!under) {
            to = rest.length;
        } else if (underKey === dragKey) {
            to = -1;                        // over its own place: nothing to move
        } else {
            to = rest.indexOf(under) + (c.x > cx ? 1 : 0);
        }
        const now = page.findIndex(e => Layout.entryKey(e) === dragKey);
        if (to >= 0 && to !== now) {
            if (pendingIndex !== to) {
                pendingIndex = to;
                reorderTimer.restart();
            }
        } else {
            pendingIndex = -1;
            reorderTimer.stop();
        }
    }

    function applyPendingMove(): void {
        reorderTimer.stop();
        if (pendingIndex >= 0 && pendingIndex !== dragIndex && dragKey) {
            dragIndex = pendingIndex;
            shownPages = Layout.move(dragBase, dragKey, currentPage, pendingIndex, perPage);
        }
        pendingIndex = -1;
    }

    function leaveFolder(): void {
        // the app leaves its folder: the panel closes, the app joins the grid under the pointer
        const folderKey = dragFromFolder;
        dragFromFolder = "";
        dragBase = Layout.takeOut(dragBase, folderKey, dragId, currentPage, undefined, perPage);
        dragKey = "a:" + dragId;
        dragIndex = -1;
        closeFolder();
        shownPages = dragBase;
    }

    function endDrag(): void {
        if (overDock) {
            dropOnDock();
            return;
        }
        flipTimer.stop();
        mergeTimer.stop();
        // let go on top of an icon: that is a folder even before its highlight came up
        if (!mergeTarget && mergeCandidate && !dragFromFolder)
            mergeTarget = mergeCandidate;
        leaveDock();
        if (!mergeTarget)
            applyPendingMove();             // dropped on a place before the others moved: it goes there
        pendingIndex = -1;
        const key = dragKey, id = dragId, fromFolder = dragFromFolder, target = mergeTarget;
        const keep = dragKey && entries[dragKey] ? entries[dragKey] : { kind: "app", id: dragId };
        const folderCell = fromFolder ? folderPanel.dropCell() : null;      // where in the open panel it lands
        let result;
        if (fromFolder) {
            result = folderPanel.dropResult();
        } else if (target) {
            const t = entries[target];
            const name = t && t.kind === "app"
                ? (launchpad.categoryOf[t.id] || launchpad.categoryOf[dragId] || i18n("Untitled")) : "";
            result = Layout.merge(dragBase, dragKey, target, name, perPage);
        } else {
            result = Layout.normalize(shownPages, perPage);
        }
        const targetSlot = target ? slots[target] : null;
        // the target app stays on screen as a ghost fading out, under the folder that appears in its place
        if (target && entries[target] && entries[target].kind === "app" && targetSlot) {
            ghostAt(entries[target].id, targetSlot.page, targetSlot.index, false);
        }
        dragProxy.keep = keep;
        dragKey = "";
        dragId = "";
        dragFromFolder = "";
        dragBase = null;
        mergeCandidate = "";
        mergeTarget = "";
        if (!fromFolder && !target) {
            dropKey = key;      // the tile stays hidden until the proxy has landed on it
        } else if (fromFolder) {
            dropCellId = id;
        }
        launchpad.save(result);
        shownPages = launchpad.pages;
        goToPage(currentPage);
        if (!folderShown) {
            openFolder = "";
        }
        // where the proxy goes: its place in the grid (the arrangement is final now), into the folder it was dropped
        // on (shrinking), or its cell in the open folder
        let to = null, scale = 1, opacity = 1;
        if (target && targetSlot && targetSlot.page === currentPage) {
            to = Qt.point(slotX(targetSlot.page, targetSlot.index) - currentPage * width, slotY(targetSlot.index));
            scale = 0.45;
            opacity = 0;
        } else if (fromFolder && folderCell) {
            to = Qt.point(folderCell.x, folderCell.y);
        } else if (!target) {
            const s = slots[key];
            if (s && s.page === currentPage) {
                to = Qt.point(slotX(s.page, s.index) - currentPage * width, slotY(s.index));
            }
        }
        if (!to) {
            // no place on this page to land on (the icon moved to another page): it simply puts itself down
            to = Qt.point(dragProxy.x, dragProxy.y);
            if (!fromFolder && !target) {
                scale = 1;
            }
        }
        flyX.from = dragProxy.x;
        flyX.to = to.x;
        flyY.from = dragProxy.y;
        flyY.to = to.y;
        flyScale.from = 1.1;
        flyScale.to = scale;
        flyOpacity.from = 0.9;
        flyOpacity.to = opacity;
        dropping = true;
        pickUp.stop();
        flyDown.restart();
    }

    // ---- onto the Dock (KEEP1 item 4) ----
    // Launchpad's drag is its own pointer, not a Qt drag, so the Dock's DropArea never saw it ("they don't find their
    // way into the dock", user 2026-12-18). Both windows share one QML engine: the pointer goes to the Dock through
    // `shared` (main.cpp) — padDrag = {x, y, id} in screen pixels (this window covers the screen from 0,0), the Dock
    // answers padOverDock at once and opens its gap there (FEAT1); padDrop = {id, n} keeps the app at that gap.
    property bool overDock: false
    property int dockDrops: 0

    function overDockAt(pos: point): bool {
        const w = stage.mapToItem(null, pos.x, pos.y);
        shared.padDrag = JSON.stringify({ x: Math.round(w.x), y: Math.round(w.y), id: dragId });
        overDock = shared.padOverDock === true;
        return overDock;
    }

    function leaveDock(): void {
        overDock = false;
        if (shared.padDrag !== "") {
            shared.padDrag = "";
        }
    }

    function dropOnDock(): void {
        const id = dragId;
        const keep = dragKey && entries[dragKey] ? entries[dragKey] : { kind: "app", id: dragId };
        shared.padDrop = JSON.stringify({ id: id, n: ++dockDrops });
        overDock = false;
        shared.padDrag = "";
        console.info("launchpad: kept in the Dock from a Launchpad drag:", id);
        if (dragFromFolder) {          // the open folder's preview of a new place goes back to its real order
            folderPanel.previewItems = null;
            folderPanel.dropIndex = -1;
        }
        flipTimer.stop();
        mergeTimer.stop();
        reorderTimer.stop();
        pendingIndex = -1;
        dragKey = "";
        dragId = "";
        dragFromFolder = "";
        dragBase = null;
        mergeCandidate = "";
        mergeTarget = "";
        // nothing is saved: the arrangement is the one from before the drag, the tile shows in its place at once
        // (dropKey stays empty) while the carried icon shrinks and fades where it was let go, into the Dock
        shownPages = launchpad.pages;
        dragProxy.keep = keep;
        flyX.from = dragProxy.x;
        flyX.to = dragProxy.x;
        flyY.from = dragProxy.y;
        flyY.to = dragProxy.y;
        flyScale.from = 1.1;
        flyScale.to = 0.6;
        flyOpacity.from = 0.9;
        flyOpacity.to = 0;
        dropping = true;
        pickUp.stop();
        flyDown.restart();
    }

    function dropLanded(): void {
        if (!dropping) {
            return;
        }
        dropping = false;
        dropKey = "";
        dropCellId = "";
        dragProxy.keep = null;
        dragProxy.scale = 1;
        dragProxy.opacity = 1;
    }

    // An icon that shrinks and fades away where it stood: a deleted app (shrink = true), the app a dropped icon
    // is about to be folded together with (fade only).
    function ghostAt(id: string, page: int, index: int, shrink: bool): void {
        if (page !== currentPage || !tilesLive) {
            return;
        }
        ghostComponent.createObject(pagesLayer, { appId: id, shrink: shrink,
                                                  x: slotX(page, index), y: slotY(index) + folderPush(page, index) });
    }

    // delete: the app shrinks away, the others close ranks
    function removeApp(id: string): void {
        const s = slots["a:" + id];
        if (s) {
            ghostAt(id, s.page, s.index, true);
        }
        launchpad.hideApp(id);
    }

    function cancelDrag(): void {
        leaveDock();
        flipTimer.stop();
        mergeTimer.stop();
        dragKey = "";
        dragId = "";
        dragFromFolder = "";
        dragBase = null;
        mergeCandidate = "";
        mergeTarget = "";
        shownPages = launchpad.pages;
        if (!folderShown) {
            openFolder = "";
        }
    }

    // ---- folders ----

    function openFolderAt(key: string): void {
        if (!entries[key] || entries[key].kind !== "folder") {
            return;
        }
        folderPanel.load(entries[key], slots[key]);
        openFolder = key;
        folderShown = true;
    }

    // a click on a folder: open it, or close it again when it is the one already open
    function toggleFolder(key: string): void {
        if (folderShown && openFolder === key) {
            closeFolder();
        } else {
            openFolderAt(key);
        }
    }

    function closeFolder(): void {
        folderPanel.commitName();
        folderShown = false;
        folderCloseTimer.restart();
    }

    // the panel's zoom has stopped (FolderPanel.qml): when it was the closing one, the folder is over
    function folderAnimationEnded(): void {
        if (!folderShown && !busy) {
            openFolder = "";
            folderCloseTimer.stop();
        }
    }

    // How far a tile moves for the open folder's panel: rows below it go down by the panel's
    // height; when that would run off the screen (a folder low on the page) the rows above
    // go up by the difference instead, as on the Mac.
    function folderPush(page: int, index: int): real {
        if (!folderShown || page !== folderPanel.page) {
            return 0;
        }
        return Math.floor(index / columns) > folderPanel.row
            ? folderPanel.fullHeight - folderPanel.lift : -folderPanel.lift;
    }

    // ---- what is drawn ----

    Item {
        id: stage

        property bool shown: false
        // true from just before the window is shown until the zoom starts: the opacity changes then (the
        // 2% of the first opening's priming frame, and back to 0) are set, not animated. Set before
        // zoomPending, because the order in which two bindings notice one change is not defined: if the
        // Behavior still ran when the 2% is set, the "2%" would be a ramp from 0 and nothing would be drawn.
        property bool still: false

        anchors.fill: parent

        // The desktop picture, defocusing as Launchpad opens (as on the Mac): the window starts fully
        // transparent, so the first frame is the desktop exactly as it was; then the sharp picture
        // dissolves into a half-blurred one and that into the fully blurred, darkened one, while the
        // desktop's icons and panels fade out under it. Three cached layers cross-fade (nothing is
        // blurred per frame), all on the render thread. KWin's own blur-behind is off (LaunchpadFx):
        // it blurs the whole desktop at full strength in the very first frame, which was the "blip".
        // Without a wallpaper picture (no desktop, plasmawindowed) KWin's blur stays and shows through.
        Item {
            id: backdrop
            anchors.fill: parent
            opacity: window.following ? window.fBackdrop : stage.shown ? 1 : window.idleOpacity
            // Opening and closing run ~270 ms, as on the Mac. Everything is an Animator (render
            // thread: GUI-thread work cannot make a frame late). Nothing starts or ends with a jump:
            // the curves are gentle at both ends (no OutCubic: its first frame already moves a sixth of
            // the way), and the three layers follow each other: sharp -> half blurred -> blurred.
            // Closed = the desktop exactly as it was: the first frame of opening and the last of closing.
            Behavior on opacity {
                enabled: window.visible && !stage.still && !window.following
                OpacityAnimator { duration: stage.shown ? 200 : 190; easing.type: stage.shown ? Easing.InOutQuad : Easing.InQuad }
            }

            Rectangle {
                anchors.fill: parent
                color: "#000000"
                opacity: wallpaperImage.status === Image.Ready ? 1 : 0.55
            }
            // The two blurred pictures are drawn ONCE per desktop picture into half-size textures that nothing redraws
            // (LPAD2 2026-12-18): as live MultiEffect layers they were blurred again whenever they came back into view -
            // the first frame of an opening took 132 ms, the first of a spread 72 ms (2015, Iris 6100, 2880x1800), so a
            // pinch showed 2 frames. Blurred anyway: half the size loses nothing. The effects are only their sources.
            MultiEffect {
                id: fullBlurSrc
                anchors.fill: parent
                source: wallpaperImage
                visible: wallpaperImage.status === Image.Ready
                autoPaddingEnabled: false
                blurEnabled: true
                blurMax: 64
                blur: 1.0
                brightness: -0.12
                saturation: -0.1
            }
            MultiEffect {
                id: midBlurSrc
                anchors.fill: parent
                source: wallpaperImage
                visible: wallpaperImage.status === Image.Ready
                autoPaddingEnabled: false
                blurEnabled: true
                blurMax: 64
                blur: 0.3
                brightness: -0.04
                saturation: -0.03
            }
            ShaderEffectSource {
                id: fullBlur
                anchors.fill: parent
                sourceItem: fullBlurSrc
                hideSource: true
                live: false
                textureSize: Qt.size(Math.round(window.width / 2), Math.round(window.height / 2))
                visible: wallpaperImage.status === Image.Ready
            }
            ShaderEffectSource {
                id: midBlur
                anchors.fill: parent
                opacity: window.following ? window.fMidBlur : stage.shown ? 0 : 1
                Behavior on opacity { enabled: window.visible && !window.following;
                    OpacityAnimator { duration: stage.shown ? 260 : 150; easing.type: stage.shown ? Easing.InQuad : Easing.OutQuad }
                }
                sourceItem: midBlurSrc
                hideSource: true
                live: false
                textureSize: fullBlur.textureSize
                visible: wallpaperImage.status === Image.Ready
            }
            // a new picture or size: draw both again (twice: the effects' own blur passes may land a frame late)
            Timer {
                id: blurRefresh
                interval: 150
                property int left: 0
                onTriggered: {
                    fullBlur.scheduleUpdate();
                    midBlur.scheduleUpdate();
                    if (--left > 0) restart();
                }
            }
            function refreshBlur(): void {
                fullBlur.scheduleUpdate();
                midBlur.scheduleUpdate();
                blurRefresh.left = 2;
                blurRefresh.restart();
            }
            onWidthChanged: refreshBlur()
            onHeightChanged: refreshBlur()
            Image {
                id: wallpaperImage
                anchors.fill: parent
                fillMode: Image.PreserveAspectCrop
                asynchronous: true
                // it is blurred anyway: half the pixels to decode, upload and blur
                sourceSize: Qt.size(Math.round(window.width / 2), Math.round(window.height / 2))
                visible: false
                onStatusChanged: if (status === Image.Ready) backdrop.refreshBlur()
            }
            // the sharp picture, the same pixels as the desktop's own wallpaper, so nothing moves
            // when it takes over from the desktop (the same decoded image as above)
            Image {
                id: sharpImage
                anchors.fill: parent
                opacity: window.following ? window.fSharp : stage.shown ? 0 : 1
                Behavior on opacity { enabled: window.visible && !window.following;
                    OpacityAnimator { duration: stage.shown ? 150 : 200; easing.type: stage.shown ? Easing.InOutQuad : Easing.InQuad }
                }
                source: wallpaperImage.source
                fillMode: wallpaperImage.fillMode
                sourceSize: wallpaperImage.sourceSize
                visible: wallpaperImage.status === Image.Ready
            }
            Rectangle {
                id: dimLayer
                anchors.fill: parent
                color: "#000000"
                opacity: window.following ? window.fDim : stage.shown ? 0.25 : 0
                Behavior on opacity { enabled: window.visible && !window.following;
                    OpacityAnimator { duration: stage.shown ? 270 : 230; easing.type: Easing.InOutQuad }
                }
                visible: wallpaperImage.status === Image.Ready
            }
        }


        // background: click closes (or leaves editing), drag turns pages, right-click menu
        MouseArea {
            id: backgroundArea
            anchors.fill: parent
            acceptedButtons: Qt.LeftButton | Qt.RightButton
            property real pressX: 0
            property bool moved: false
            onPressed: mouse => {
                pressX = mouse.x;
                moved = false;
            }
            onPositionChanged: mouse => {
                if (!pressed || window.searching || window.openFolder) {
                    return;
                }
                if (Math.abs(mouse.x - pressX) > 8) {
                    moved = true;
                }
                if (moved) {
                    if (!window.swiping) {
                        window.grabSlide();
                        pressX = mouse.x - window.swipeOffset;
                    }
                    window.swiping = true;
                    window.trail(mouse.x - pressX - window.swipeOffset);
                    window.swipeOffset = mouse.x - pressX;
                }
            }
            onReleased: mouse => {
                if (moved) {
                    window.snapSwipe();
                }
            }
            onClicked: mouse => {
                if (moved) {
                    return;
                }
                if (mouse.button === Qt.RightButton) {
                    window.backgroundMenu(mouse.x, mouse.y);
                } else if (window.openFolder) {
                    window.closeFolder();
                } else if (window.editing) {
                    window.finishEditing();
                } else {
                    window.dismiss();
                }
            }
            onWheel: wheel => window.wheel(wheel)
        }

        // everything but the backdrop zooms in on opening and out on closing, as on the Mac
        Item {
            id: content
            width: parent.width
            height: parent.height
            opacity: window.following ? window.fContentOpacity : stage.shown ? 1 : window.idleOpacity
            // pack D4 A, the fade he picked (user 2026-12-18 04:54, overrides D4 B "fly out of the Dock icon"): the
            // icons fade in while settling from slightly larger, as on the Mac (Atelier mac-launchpad: 115 % -> 100 %,
            // 250 ms OutCubic); closing plays it back. Scale about the centre: no move, so only two render-thread
            // Animators (opacity, scale) on the same duration.
            readonly property real fadeFrom: window.reduceMotion ? 1.0 : 1.15   // not "flyScale": that id is the drop animation
            scale: window.following ? window.fContentScale : stage.shown ? 1 : content.fadeFrom
            readonly property int fadeDuration: window.reduceMotion ? 150 : 250
            readonly property int fadeEasing: stage.shown ? Easing.OutCubic : Easing.InCubic
            Behavior on opacity {
                enabled: window.visible && !stage.still && !window.following
                // closing: the icons fade out with the backdrop (190 ms InQuad), so they never hang over a sharp desktop
                OpacityAnimator { duration: stage.shown ? content.fadeDuration : 190; easing.type: stage.shown ? Easing.OutCubic : Easing.InQuad }
            }
            Behavior on scale { enabled: window.visible && !window.following;
                ScaleAnimator {
                    duration: content.fadeDuration
                    easing.type: content.fadeEasing
                    // the longest part of closing: when it stops, the window can go (closeTimer is only the fallback)
                    onRunningChanged: {
                        if (!running) {
                            window.closeFinished();
                        }
                    }
                }
            }

            // ---- search ----
            Rectangle {
                id: searchField
                width: Math.round(window.width * 0.2)
                height: 24
                radius: 12
                anchors.horizontalCenter: parent.horizontalCenter
                y: window.insetTop + Math.round((window.gridTop - window.insetTop) * 0.36)
                color: Qt.rgba(1, 1, 1, searchInput.activeFocus || window.searching ? 0.92 : 0.82)
                border.color: Qt.rgba(0, 0, 0, 0.35)
                // out of the way while arranging, and while a folder lifts the rows under it
                opacity: window.editing || window.folderShown ? 0 : 1
                Behavior on opacity { enabled: window.visible; OpacityAnimator { duration: Motion.microDuration } }

                Kirigami.Icon {
                    id: glass
                    source: "search"
                    width: 14
                    height: 14
                    anchors.left: parent.left
                    anchors.leftMargin: 8
                    anchors.verticalCenter: parent.verticalCenter
                    color: "#555555"
                    isMask: true
                }
                TextInput {
                    id: searchInput
                    anchors.left: glass.right
                    anchors.leftMargin: 5
                    anchors.right: parent.right
                    anchors.rightMargin: 10
                    anchors.verticalCenter: parent.verticalCenter
                    font.pixelSize: 13
                    color: "#202020"
                    selectionColor: "#7fa7d8"
                    clip: true
                    Keys.onReturnPressed: {
                        if (window.searchResults.length) {
                            window.launch(window.searchResults[0].id);
                        }
                    }
                    Keys.onLeftPressed: event => {
                        if (text.length === 0) {
                            window.goToPage(window.currentPage - 1);
                        } else {
                            event.accepted = false;
                        }
                    }
                    Keys.onRightPressed: event => {
                        if (text.length === 0) {
                            window.goToPage(window.currentPage + 1);
                        } else {
                            event.accepted = false;
                        }
                    }
                    Text {
                        anchors.fill: parent
                        verticalAlignment: Text.AlignVCenter
                        text: i18n("Search")
                        color: "#8a8a8a"
                        font: searchInput.font
                        visible: searchInput.text.length === 0
                    }
                }
            }

            // ---- the pages ----
            Item {
                id: pagesLayer
                // x is set from window.restX (placePages) while at rest or following the fingers, and moved by slideAnim
                // (a render-thread animator started by hand) while a page turn runs
                x: 0
                Component.onCompleted: x = window.restX
                width: window.width * window.pageCount
                height: window.height
                // searching swaps the pages for the results with a short cross-fade (nothing is rebuilt: the pages
                // stay as they are underneath, just not drawn at 0 and not clickable)
                opacity: window.searching ? 0 : 1
                enabled: !window.searching
                Behavior on opacity { enabled: window.visible; OpacityAnimator { duration: 160; easing.type: Easing.InOutQuad } }

                Repeater {
                    id: tileRepeater
                    model: tileModel
                    delegate: Item {
                        id: tile

                        required property string key
                        readonly property var entry: window.entries[key]
                        // ints and strings: equal values stop the change from going further
                        readonly property int page: window.slots[key] ? window.slots[key].page : 0
                        readonly property int slotIndex: window.slots[key] ? window.slots[key].index : 0
                        readonly property bool isFolder: !!entry && entry.kind === "folder"
                        readonly property string appId: entry && !isFolder ? entry.id : ""
                        readonly property string folderName: isFolder ? entry.name : ""
                        readonly property string folderItems: isFolder ? entry.items.join("\n") : ""
                        readonly property bool dragged: window.dragKey === key || window.dropKey === key
                        readonly property bool isMergeTarget: window.mergeTarget === key
                        property bool placed: false

                        width: window.cellW
                        height: window.cellH
                        x: window.slotX(page, slotIndex)
                        y: window.slotY(slotIndex) + window.folderPush(page, slotIndex)
                        z: isMergeTarget ? 1 : 0
                        visible: !!entry
                        // dimmed only while the panel is open (not while it closes, e.g. after an app is dragged out of it)
                        opacity: window.folderShown && window.openFolder !== key ? 0.3 : 1

                        Behavior on x { enabled: window.visible && (tile.placed); XAnimator { duration: Motion.sweepDuration; easing.type: Motion.sweepEasing } }
                        // Rearranging (a drag) moves tiles on the grow curve; opening or closing a folder moves the rows it pushes apart and
                        // dims the others on the folder's own curve and time, in step with its panel (FolderPanel.qml)
                        readonly property bool folderMotion: window.openFolder !== ""
                        Behavior on y {
                            enabled: window.visible && (tile.placed)
                            YAnimator {
                                duration: !tile.folderMotion ? Motion.growDuration : (window.folderShown ? folderPanel.openMs : folderPanel.closeMs)
                                easing.type: !tile.folderMotion ? Motion.growEasing : Easing.BezierSpline
                                easing.bezierCurve: window.folderShown ? folderPanel.openCurve : folderPanel.closeCurve
                            }
                        }
                        Behavior on opacity { enabled: window.visible;
                            OpacityAnimator {
                                duration: !tile.folderMotion ? Motion.microDuration : (window.folderShown ? folderPanel.openMs : folderPanel.closeMs)
                                easing.type: !tile.folderMotion ? Motion.microEasing : Easing.BezierSpline
                                easing.bezierCurve: window.folderShown ? folderPanel.openCurve : folderPanel.closeCurve
                            }
                        }
                        // a tile made while Launchpad is open (the folder a drop forms) zooms and fades in; placed turns the
                        // Behaviors on, so what is set up at creation does not animate
                        property bool appeared: true
                        Component.onCompleted: {
                            if (window.tilesLive) {
                                appeared = false;
                            }
                            Qt.callLater(() => { tile.placed = true; tile.appeared = true; });
                        }

                        TileArt {
                            id: art
                            window: window
                            isFolder: tile.isFolder
                            appId: tile.appId
                            folderName: tile.folderName
                            folderItems: tile.folderItems
                            jiggle: window.editing && !tile.dragged && Math.abs(tile.page - window.currentPage) <= 1
                            visible: !tile.dragged
                            scale: tile.appeared ? 1 : 0.8
                            opacity: tile.appeared ? 1 : 0
                            Behavior on scale { enabled: window.visible && (tile.placed); ScaleAnimator { duration: 200; easing.type: Easing.OutCubic } }
                            Behavior on opacity { enabled: window.visible && (tile.placed); OpacityAnimator { duration: 160 } }
                            mergeHighlight: tile.isMergeTarget
                            closeBox: window.editing && !tile.isFolder
                        }

                        MouseArea {
                            id: tileMouse
                            x: (window.cellW - window.iconSize) / 2 - 6
                            y: window.iconTop - 6
                            width: window.iconSize + 12
                            height: window.iconSize + window.labelHeight + 12
                            acceptedButtons: Qt.LeftButton | Qt.RightButton
                            pressAndHoldInterval: 700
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
                                const p = mapToItem(stage, mouse.x, mouse.y);
                                if (!dragging && Math.hypot(mouse.x - pressPos.x, mouse.y - pressPos.y) > 8 && !window.openFolder) {
                                    dragging = true;
                                    const origin = tileMouse.mapToItem(stage, 0, 0);
                                    window.beginDrag(tile.key, tile.isFolder ? "folder:" + tile.key : tile.entry.id, "", p,
                                                     Qt.point(p.x - origin.x + tileMouse.x - (window.cellW - window.iconSize) / 2,
                                                              p.y - origin.y + tileMouse.y - window.iconTop));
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
                                    window.tileMenu(tile, mapToItem(stage, mouse.x, mouse.y));
                                } else if (tile.isFolder) {
                                    window.toggleFolder(tile.key);
                                } else if (!window.editing) {
                                    window.launch(tile.entry.id);
                                }
                            }
                            onWheel: wheel => window.wheel(wheel)
                        }

                        // the close box: above the icon's own mouse area, which covers most of it
                        MouseArea {
                            enabled: art.closeBox && !tile.dragged
                            x: (window.cellW - window.iconSize) / 2 - 9 - 4
                            y: window.iconTop - 9 - 4
                            width: 34
                            height: 34
                            onClicked: window.removeApp(tile.entry.id)
                        }
                    }
                }
            }

            // ---- search results: one page of matches ----
            Item {
                anchors.fill: parent
                opacity: window.searching ? 1 : 0
                enabled: window.searching
                Behavior on opacity { enabled: window.visible; OpacityAnimator { duration: 160; easing.type: Easing.InOutQuad } }
                Repeater {
                    model: window.perPage
                    delegate: Item {
                        id: result
                        required property int index
                        readonly property var modelData: window.searchResults[index] || null
                        readonly property string appId: modelData ? modelData.id : ""
                        visible: appId !== ""
                        width: window.cellW
                        height: window.cellH
                        x: window.sideMargin + (index % window.columns) * window.cellW
                        y: window.gridTop + Math.floor(index / window.columns) * window.cellH
                        TileArt {
                            window: window
                            appId: result.appId
                            selected: result.index === 0
                        }
                        MouseArea {
                            x: (window.cellW - window.iconSize) / 2 - 6
                            y: window.iconTop - 6
                            width: window.iconSize + 12
                            height: window.iconSize + window.labelHeight + 12
                            acceptedButtons: Qt.LeftButton | Qt.RightButton
                            onClicked: mouse => {
                                if (mouse.button === Qt.RightButton) {
                                    window.appMenu(result.appId, mapToItem(stage, mouse.x, mouse.y), false);
                                } else {
                                    window.launch(result.appId);
                                }
                            }
                        }
                    }
                }
                Text {
                    anchors.centerIn: parent
                    visible: window.searchResults.length === 0
                    text: i18n("No Results")
                    color: "white"
                    opacity: 0.7
                    font.pixelSize: 22
                    style: Text.Raised
                    styleColor: Qt.rgba(0, 0, 0, 0.6)
                }
            }

            // ---- the open folder ----
            FolderPanel {
                id: folderPanel
                window: window
            }

            // ---- page dots ----
            Row {
                id: dots
                anchors.horizontalCenter: parent.horizontalCenter
                y: window.height - window.insetBottom - Math.round(window.areaH * 0.07)
                spacing: 10
                opacity: !window.searching && window.pageCount > 1 ? 1 : 0
                enabled: !window.searching && window.pageCount > 1
                Behavior on opacity { enabled: window.visible; OpacityAnimator { duration: 160 } }
                Repeater {
                    model: window.pageCount
                    delegate: Rectangle {
                        id: dot
                        required property int index
                        width: 8
                        height: 8
                        radius: 4
                        color: "white"
                        opacity: index === window.currentPage ? 0.95 : 0.35
                        Behavior on opacity { enabled: window.visible; OpacityAnimator { duration: Motion.microDuration } }
                        // pressing a dot swells it a little, as a button answers a press
                        scale: dotMouse.pressed ? 1.35 : 1
                        Behavior on scale { enabled: window.visible; ScaleAnimator { duration: 90 } }
                        MouseArea {
                            id: dotMouse
                            anchors.fill: parent
                            anchors.margins: -5
                            onClicked: window.goToPage(dot.index)
                        }
                    }
                }
            }

            // ---- the dragged icon ----
            // Picked up (scale 1 -> 1.1, a little see-through) and put down (it flies to its place, or into the folder
            // it is dropped on, and the real tile shows when it gets there): all render-thread animators; only the
            // pointer's own movement sets its position (1:1, a binding to the pointer).
            TileArt {
                id: dragProxy
                window: window
                visible: window.busy || window.dropping
                readonly property var entry: window.dragKey && window.entries[window.dragKey] ? window.entries[window.dragKey] : null
                property var keep: null         // the entry while it flies after the drop (window.dragKey is clear by then)
                isFolder: !!(entry || keep) && (entry || keep).kind === "folder"
                appId: isFolder ? "" : (window.dragId.length ? (entry ? entry.id : window.dragId) : (keep ? keep.id : ""))
                folderName: isFolder ? (entry || keep).name : ""
                folderItems: isFolder ? (entry || keep).items.join("\n") : ""
                x: window.dragPos.x - window.grabOffset.x - (window.cellW - window.iconSize) / 2
                y: window.dragPos.y - window.grabOffset.y - window.iconTop
                width: window.cellW
                height: window.cellH
                hideLabel: true
                z: 10
            }
            ParallelAnimation {
                id: pickUp
                ScaleAnimator { target: dragProxy; from: 1; to: 1.1; duration: 120; easing.type: Easing.OutCubic }
                OpacityAnimator { target: dragProxy; from: 1; to: 0.9; duration: 120 }
            }
            ParallelAnimation {
                id: flyDown
                onFinished: window.dropLanded()
                XAnimator { id: flyX; target: dragProxy; duration: 210; easing.type: Easing.OutCubic }
                YAnimator { id: flyY; target: dragProxy; duration: 210; easing.type: Easing.OutCubic }
                ScaleAnimator { id: flyScale; target: dragProxy; duration: 210; easing.type: Easing.OutCubic }
                OpacityAnimator { id: flyOpacity; target: dragProxy; duration: 210; easing.type: Easing.OutQuad }
            }
        }

    }

    // ---- test steps (main.qml testHook) ----

    // [{after: ms, do: "page"|"edit"|"done"|"folder"|"closeFolder"|"search"|"drag"|"drop"|"menu"|"close"|"open"|"hide", arg}]
    function runTestSteps(steps: var): void {
        let t = 0;
        for (const step of steps) {
            t += step.after || 0;
            testStepComponent.createObject(window, { interval: Math.max(1, t), step: step });
        }
    }

    function runTestStep(step: var): void {
        console.log("TESTSTEP", step.do, JSON.stringify(step.arg === undefined ? "" : step.arg));
        const iconAt = i => Qt.point(sideMargin + (i % columns) * cellW + cellW / 2,
                                     gridTop + Math.floor(i / columns) * cellH + iconTop + iconSize / 2);
        switch (step.do) {
        case "page": goToPage(step.arg); break;
        case "edit": editing = true; break;
        case "done": finishEditing(); break;
        case "folder": {
            const f = (shownPages[currentPage] || []).find(e => e.kind === "folder");
            if (f) {
                openFolderAt(Layout.entryKey(f));
            }
            break;
        }
        case "closeFolder": closeFolder(); break;
        case "toggleFolder": {
            const f = (shownPages[currentPage] || []).find(e => e.kind === "folder");
            if (f) {
                toggleFolder(Layout.entryKey(f));
            }
            break;
        }
        case "dragOut": {   // pick up the first app of the open folder, carry it to the grid index arg
            const f = (launchpad.pages[currentPage] || []).find(e => e.kind === "folder");
            const key = f ? Layout.entryKey(f) : "";
            if (f && f.items.length) {
                const id = f.items[0];
                beginDrag("a:" + id, id, key, iconAt(0), Qt.point(iconSize / 2, iconSize / 2));
                updateDrag(iconAt(step.arg));
                console.log("DRAGOUT shown", folderShown, "open", openFolder, "from", dragFromFolder, "key", dragKey);
            } else {
                console.log("DRAGOUT no folder", key, openFolder);
            }
            break;
        }
        case "search": searchInput.text = step.arg; break;
        case "drag": {      // pick up the icon at index arg[0], carry it to index arg[1] (+ arg[2] px); arg[3], arg[4]:
                            // where in the icon it is held, as a fraction of its size (default its middle, 0.5)
            const e = (shownPages[currentPage] || [])[step.arg[0]];
            if (e) {
                const g = Qt.point(iconSize * (step.arg[3] ?? 0.5), iconSize * (step.arg[4] ?? 0.5));
                const from = iconAt(step.arg[0]);
                beginDrag(Layout.entryKey(e), e.kind === "app" ? e.id : "folder:" + e.key, "",
                          Qt.point(from.x + g.x - iconSize / 2, from.y + g.y - iconSize / 2), g);
                const to = iconAt(step.arg[1]);
                updateDrag(Qt.point(to.x + (step.arg[2] || 0) + g.x - iconSize / 2, to.y + g.y - iconSize / 2));
            }
            break;
        }
        case "move": {      // the held icon's middle to a point between icon arg[0] and icon arg[1] (arg[2] = 0..1), like a hand does
            const a = iconAt(step.arg[0]), b = iconAt(step.arg[1]), f = step.arg[2];
            updateDrag(Qt.point(a.x + (b.x - a.x) * f + grabOffset.x - iconSize / 2,
                                a.y + (b.y - a.y) * f + grabOffset.y - iconSize / 2));
            break;
        }
        case "probe": {     // each folder tile's fade state (and a jiggling app's, for comparison)
            const out = [];
            for (let i = 0; i < tileRepeater.count; ++i) {
                const t = tileRepeater.itemAt(i);
                if (t && (t.isFolder || i === 2)) {
                    const a = t.children.find(c => c.hasOwnProperty("jiggle"));
                    out.push(t.key + " tile.op=" + t.opacity.toFixed(2) + " appeared=" + t.appeared + " placed=" + t.placed
                             + " art.op=" + (a ? a.opacity.toFixed(2) : "?") + " art.vis=" + (a ? a.visible : "?") + " jiggle=" + (a ? a.jiggle : "?"));
                }
            }
            console.log("TESTPROBE t=" + Date.now() + " folderShown=" + folderShown + " openFolder=" + openFolder + " dropping=" + dropping
                        + " dropKey=" + dropKey + " | " + out.join(" | "));
            break;
        }
        case "state":
            console.log("TESTSTATE t=" + Date.now() + " mt.running=" + mergeTimer.running + " rt=" + reorderTimer.running + " candidate=" + mergeCandidate + " target=" + mergeTarget + " pending=" + pendingIndex
                        + " page=" + JSON.stringify((shownPages[currentPage] || []).slice(0, 8).map(Layout.entryKey)));
            break;
        case "dragTo": {    // KEEP1: pick up the icon at index arg[0], carry it to the window point (arg[1], arg[2])
            const e = (shownPages[currentPage] || [])[step.arg[0]];
            if (e) {
                const g = Qt.point(iconSize / 2, iconSize / 2);
                const from = iconAt(step.arg[0]);
                if (!dragId) {
                    beginDrag(Layout.entryKey(e), e.kind === "app" ? e.id : "folder:" + e.key, "", from, g);
                }
                updateDrag(stage.mapFromItem(null, step.arg[1], step.arg[2]));
            }
            break;
        }
        case "drop": endDrag(); break;
        case "menu": backgroundMenu(width / 2, height / 2); break;
        case "close": dismiss(); break;
        case "open": open(); break;
        case "hide": {
            const e = (shownPages[currentPage] || [])[step.arg];
            if (e && e.kind === "app") {
                launchpad.hideApp(e.id);
            }
            break;
        }
        }
    }

    // ---- menus ----

    function appMenu(id: string, pos: point, inLaunchpad: bool): void {
        const items = launchpad.actionsFor(id).slice();
        if (inLaunchpad) {
            if (items.length) {
                items.push({ separator: true });
            }
            items.push({ text: i18n("Remove from Launchpad"), icon: "list-remove", run: () => removeApp(id) });
        }
        contextMenu.open(items, (actionId, argument) => {
            launchpad.runAction(id, actionId, argument);
            if (actionId !== "keepInDock") {
                dismiss();
            }
        }, pos.x, pos.y);
    }

    function tileMenu(tile: Item, pos: point): void {
        if (tile.isFolder) {
            contextMenu.open([
                { text: i18n("Open Folder"), icon: "folder-open", run: () => openFolderAt(tile.key) },
                { text: i18n("Rename…"), icon: "edit-rename", run: () => { openFolderAt(tile.key); folderPanel.editName(); } },
            ], null, pos.x, pos.y);
        } else {
            appMenu(tile.entry.id, pos, true);
        }
    }

    function backgroundMenu(x: real, y: real): void {
        const hidden = launchpad.hiddenApps.length;
        contextMenu.open([
            { text: editing ? i18n("Done Arranging") : i18n("Arrange Icons"), icon: "transform-move",
              run: () => { if (editing) finishEditing(); else editing = true; } },
            { separator: true },
            { text: hidden ? i18np("Show the Removed App", "Show the %1 Removed Apps", hidden) : i18n("No Apps Removed"),
              icon: "view-visible", enabled: hidden > 0, run: () => launchpad.showHiddenApps() },
            // "Add to Launchpad" (the Application Launcher's item, now here): each removed app on its own
            ...(hidden ? [{ text: i18n("Add to Launchpad"), subActions: launchpad.hiddenApps.slice(0, 20)
                .filter(id => launchpad.appById[id])
                .map(id => ({ text: launchpad.appById[id].name, icon: launchpad.appById[id].icon,
                              run: () => launchpad.addApp(id) })) }] : []),
            { text: i18n("Rearrange by Name"), icon: "view-sort-ascending-name", run: () => launchpad.resetArrangement() },
        ], null, x, y);
    }

    // the window's default property takes only items: everything else lives here
    readonly property list<QtObject> helpers: [
        Component {
            id: ghostComponent
            Item {
                id: ghost
                property string appId
                property bool shrink: true
                width: window.cellW
                height: window.cellH
                z: 5
                TileArt {
                    window: window
                    appId: ghost.appId
                    anchors.fill: parent
                }
                ParallelAnimation {
                    running: true
                    onFinished: ghost.destroy()
                    ScaleAnimator { target: ghost; from: 1; to: ghost.shrink ? 0.55 : 0.8; duration: 200; easing.type: Easing.OutCubic }
                    OpacityAnimator { target: ghost; from: 1; to: 0; duration: 190; easing.type: Easing.InQuad }
                }
            }
        },
        Component {
            id: testStepComponent
            Timer {
                property var step
                running: true
                onTriggered: {
                    window.runTestStep(step);
                    destroy();
                }
            }
        },

        Timer {
            // the desktop's wallpaper settings are not there yet at login: try again a few times
            id: wallpaperTimer
            property int tries: 0
            interval: 3000
            repeat: true
            onTriggered: {
                window.updateWallpaper();
                if (String(wallpaperImage.source) !== "" || ++tries >= 5) {
                    stop();
                }
            }
        },
        Timer {
            id: showTimer
            interval: 120
            onTriggered: {
                if (window.zoomPending) {
                    window.startZoom();
                }
            }
        },
        Timer {
            // test dump (MACDOCK_DUMP): what the open Launchpad holds once the zoom has had time to finish
            interval: 1500
            running: dumpPositions && stage.shown
            onTriggered: console.info("launchpad-dump apps", window.launchpad.apps.length, "pages",
                                     window.shownPages.map(p => p.length).join(","), "tiles", tileRepeater.count,
                                     "content", content.opacity, content.scale, content.x, content.y,
                                     "fadeFrom", content.fadeFrom, "visible", window.visible,
                                     "size", window.width, window.height, "still", stage.still)
        },
        Timer {
            // test dump (MACDOCK_DUMP, KEEP1): page 0's order and its first tiles' centres (window = screen px), so a
            // nested test can carry a tile with the real pointer and compare the grid before/after
            interval: 1600
            running: dumpPositions && stage.shown
            onTriggered: {
                const page = (window.launchpad.pages[0] || []).map(e => Layout.entryKey(e));
                console.info("launchpad-order", page.join(","));
                for (let i = 0; i < Math.min(page.length, 8); ++i) {
                    console.info("launchpad-tile", i, page[i], Math.round(window.slotX(0, i) + window.cellW / 2),
                                 Math.round(window.slotY(i) + window.iconTop + window.iconSize / 2));
                }
            }
        },
        Timer {
            // fallback only: closing normally ends when the zoom's animator stops (closeFinished)
            id: closeTimer
            interval: window.reduceMotion ? 200 : 420   // Reduce Motion: no zoom animator to end closing, the 190 ms fade does
            onTriggered: {
                window.closing = false;
                if (window.visible) {
                    host.setShown(false);
                }
            }
        },
        Timer {
            // in case the animator never reports that it stopped (nothing to move)
            id: slideSafety
            onTriggered: {
                if (window.slideActive) {
                    window.slideActive = false;
                    window.placePages();
                }
            }
        },
        XAnimator {
            id: slideAnim
            target: pagesLayer
            duration: window.sweepMs
            easing.type: Easing.BezierSpline
            easing.bezierCurve: window.sweepCurve
            onRunningChanged: {
                if (!running && window.slideActive) {
                    window.slideActive = false;
                    window.placePages();
                }
            }
        },
        ListModel {
            id: tileModel
        },
        Timer {
            id: swipeEnd
            // Qt on Wayland sends no ScrollEnd: a touchpad swipe has ended when no event has come for this long (the
            // touchpad reports every 8-16 ms; the interval is set from the swipe's own event rate, 30-45 ms). It was a
            // fixed 100 ms: the page stood still that long before the slide began.
            interval: 40
            onTriggered: window.snapSwipe()
        },
        Timer {
            id: flipTimer
            property int step: 0
            interval: 600
            repeat: true
            onTriggered: {
                const next = window.currentPage + step;
                if (next >= 0 && next < window.pageCount) {
                    window.goToPage(next);
                    window.dragIndex = -1;
                    window.hitTest(window.dragPos);
                }
            }
        },
        Timer {
            id: reorderTimer
            interval: 220
            onTriggered: window.applyPendingMove()
        },
        Timer {
            id: mergeTimer
            interval: 350
            onTriggered: window.mergeTarget = window.mergeCandidate
        },
        Timer {
            // only a fallback now: the panel's own animation says when it has closed (folderAnimationEnded)
            id: folderCloseTimer
            interval: 450
            onTriggered: {
                // a drag out of the folder still runs in the panel's delegate: keep it until the drop
                if (!window.folderShown && !window.busy) {
                    window.openFolder = "";
                }
            }
        },
        ContextMenu {
            id: contextMenu
            visualParent: stage
        }
    ]
}
