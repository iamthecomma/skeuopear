/*
    Skeuopear Zoom (started in the R1G motion lab) — maximise, full screen and tiling without stretching. JS + GLSL, no C++.
    SPDX-License-Identifier: GPL-3.0-or-later

    Any frame change that is not an interactive move/resize and changes the size (maximise, restore, full
    screen, quick tile, scripted resize) animates the frame from the old rect to the new one; zoom.frag
    draws the NEW window texture inside the moving rect as a smart nine-slice with contents at scale 1
    (RULES 2026-12-12: never stretch contents, not even while the app has not drawn its new size).
*/
"use strict";

const POOL = 4;

class Zoom {
    // durations read at each animation start, so a global speed change (AnimationDurationFactor) applies at once (R2K try desk)
    get duration() { return animationTime(200); }
    get shrinkDuration() { return animationTime(176); }
    get fsDuration() { return animationTime(336); }
    // Reduce Motion (D4/alone.4, MOTION1): skeuopearrc [Motion] ReduceMotion, mirrored into kwinrc [Effect-skeuopear_zoom]
    // by /usr/libexec/skeuopear/motion-sync (KWin's reconfigureEffect makes it live); read at every start. On: the frame
    // is at its new size at once and the new layout fades in over the app's background (contents at scale 1), 150 ms;
    // full screen: the other windows fade, they do not slide.
    get reduce() { return effect.readConfig("ReduceMotion", false) === true; }
    get fadeDuration() { return animationTime(150); }

    constructor() {
        // RUN 1 FINAL (user 2026-12-15), speed x0.8: maximise B 250/220 ms -> 200/176; full screen A 420 -> 336 ms
        this.fade = effect.readConfig("CrossFade", false);
        this.maxB = effect.readConfig("MaximiseFadeIn", true);
        this.slideOnMax = effect.readConfig("DebugSlideOnMax", false); // lab only: same slide-away on maximise/restore  // B' shader-only: bar + app background, new layout fades in (FINAL maximise B)  // OFF: CrossFadePrevious bypasses zoom.frag and magnifies the old snapshot (R1G2 run 5) -> B needs C++
        this.pool = [];
        const traits = Effect.MapTexture | Effect.Modulate | Effect.AdjustSaturation;
        for (let i = 0; i < POOL; i++) this.pool.push({ id: effect.addFragmentShader(traits, "zoom.frag"), window: null });
        console.log("skeuopear_zoom: shaders " + JSON.stringify(this.pool.map(s => s.id)));
        effect.animationEnded.connect(this.ended.bind(this));
        effects.windowAdded.connect(this.manage.bind(this));
        for (const w of effects.stackingOrder) this.manage(w);
    }

    manage(w) {
        w.windowStartUserMovedResized.connect(w => { w.zoomUser = true; });
        w.windowFinishUserMovedResized.connect(w => { w.zoomUser = false; });
        w.windowFrameGeometryChanged.connect(this.changed.bind(this));
        w.windowMaximizedStateAboutToChange.connect(this.maxAbout.bind(this));
        w.windowFullScreenChanged.connect(this.fsChanged.bind(this));
        // un-full-screen: KWin first reports a stale expanded size (full screen frame + shadow), then the real one; re-fit
        // the running animation from where the frame is drawn now (R1G3 fsdbg3: title bar cut for the first third)
        if (w.windowExpandedGeometryChanged) w.windowExpandedGeometryChanged.connect(w => {
            if (!w.zoomAnim || w.zoomRefit || !w.zoomTo) return;
            w.zoomRefit = true; console.log("skeuopear_zoom: refit on expandedGeometry " + JSON.stringify([w.expandedGeometry.width, w.expandedGeometry.height]));
            this.changed(w, w.zoomFrom, true); w.zoomRefit = false;
        });
        else console.log("skeuopear_zoom: no windowExpandedGeometryChanged signal");
    }

    maxAbout(w) {
        // maximise "complete" (R2Z): the C++ effect skeuopear_maximise animates maximise/restore when it is loaded (it
        // refuses to load on a KWin version it was not built for) -> leave this size change to it; else B' below
        // ANIM1: also when the user picked KWin's own "maximize" in System Settings (same exclusive category as
        // skeuopear_maximise): one maximise animation, never two
        const loaded = (id) => typeof effects.isEffectLoaded === "function" && effects.isEffectLoaded(id);
        w.zoomMaxCpp = (loaded("skeuopear_maximise") || loaded("maximize")) ? Date.now() + 1500 : 0;
        // maximise B: KWin snapshots the old window now (CrossFadePrevious) and fades it out over the new layout
        if (!this.fade || !w.visible) return;
        if (w.zoomFade) cancel(w.zoomFade);
        w.zoomFade = animate({ window: w, duration: this.duration,
            animations: [{ type: Effect.CrossFadePrevious, from: 0.0, to: 1.0, curve: QEasingCurve.InOutSine }] });
    }

    onCurrent(o) {
        // 6.8.4: EffectWindow.onCurrentDesktop may be missing (undefined -> every window skipped, run 5) -> derive it
        if (typeof o.onCurrentDesktop === "boolean") return o.onCurrentDesktop;
        if (o.onAllDesktops) return true;
        const d = o.desktops || [];
        return d.length === 0 || d.some(x => x === effects.currentDesktop || (x && effects.currentDesktop && x.id === effects.currentDesktop.id));
    }

    fsChanged(w) {
        w.zoomFsUntil = Date.now() + this.fsDuration + 50; w.zoomLastFs = w.fullScreen;
        this.slideOthers(w, w.fullScreen);
    }

    slideOthers(w, on) {
        // full screen A: the rest of the desktop slides 35 % away and darkens while the window grows (own Space)
        const reduce = this.reduce;
        const X = reduce ? 0 : -0.35 * effects.virtualScreenGeometry.width;
        const dur = reduce ? this.fadeDuration : this.fsDuration;
        let n = 0;
        for (const o of effects.stackingOrder) {
            const info = o.caption + " vis=" + o.visible + " min=" + o.minimized + " cur=" + o.onCurrentDesktop + "/" + this.onCurrent(o)
                + " normal=" + o.normalWindow + " desk=" + o.desktopWindow + " dock=" + o.dock;
            if (o === w || o.minimized || o.desktopWindow || o.dock || !this.onCurrent(o)) { console.log("skeuopear_zoom: fs skip " + info); continue; }
            if (!o.normalWindow && !o.dialog && !o.utility) { console.log("skeuopear_zoom: fs skip " + info); continue; }
            if (o.zoomFsAnim) cancel(o.zoomFsAnim);
            o.zoomFsAnim = animate({ window: o, duration: dur, keepAlive: false, animations: [
                { type: Effect.Translation, from: { value1: on ? 0 : X, value2: 0 }, to: { value1: on ? X : 0, value2: 0 }, curve: QEasingCurve.InOutSine },
                { type: Effect.Opacity, from: on ? 1.0 : 0.0, to: on ? 0.0 : 1.0, curve: QEasingCurve.InOutSine }] });
            console.log("skeuopear_zoom: fs slide " + info + " anim=" + o.zoomFsAnim); n++;
        }
        console.log("skeuopear_zoom: fullscreen " + on + (reduce ? " faded " : " slid ") + n);
    }

    slot(w) {
        const s = this.pool.find(p => p.window === w) || this.pool.find(p => p.window === null);
        if (s) s.window = w;
        return s;
    }

    changed(w, old, refit) {
        const N = w.geometry;
        if (w.zoomUser || !w.visible || w.minimized || old.width < 2 || old.height < 2) return;
        if (!refit && Math.abs(N.width - old.width) < 2 && Math.abs(N.height - old.height) < 2) return; // moves only
        if (!refit && w.zoomMaxCpp && Date.now() < w.zoomMaxCpp) { w.zoomMaxCpp = Date.now() + 400; console.log("skeuopear_zoom: maximise left to skeuopear_maximise"); return; }
        if (!w.normalWindow && !w.dialog) return;
        // an animation already running: restart it from where the frame is drawn now
        let from = { x: old.x, y: old.y, width: old.width, height: old.height };
        if (w.zoomAnim && w.zoomFrom && w.zoomTo) {
            const k = Math.min(1, (Date.now() - w.zoomStart) / (w.zoomDur || this.duration));
            const e = 1 - Math.pow(1 - k, 3);
            const f = w.zoomFrom, t = w.zoomTo;
            from = { x: f.x + (t.x - f.x) * e, y: f.y + (t.y - f.y) * e, width: f.width + (t.width - f.width) * e, height: f.height + (t.height - f.height) * e };
            cancel(w.zoomAnim); delete w.zoomAnim;
        }
        const reduce = this.reduce;
        if (reduce) from = { x: N.x, y: N.y, width: N.width, height: N.height }; // Reduce Motion: no frame travel
        const s = this.slot(w);
        if (!s) return;
        const E = w.expandedGeometry, cr = w.contentsRect; // 6.8.4 EffectWindow: no clientGeometry/bufferGeometry
        const C = { x: N.x + cr.x, y: N.y + cr.y, width: cr.width, height: cr.height };
        const pad = 40; // room for the drawn shadow
        const ux = Math.min(from.x, N.x) - pad, uy = Math.min(from.y, N.y) - pad;
        const U = { x: ux, y: uy, width: Math.max(from.x + from.width, N.x + N.width) + pad - ux, height: Math.max(from.y + from.height, N.y + N.height) + pad - uy };
        // hold the frame so the (expanded) quad covers U
        const sx = U.width / E.width, sy = U.height / E.height;
        const hold = { value1: N.width * sx, value2: N.height * sy };
        const ecx = E.x + E.width / 2, ecy = E.y + E.height / 2, ncx = N.x + N.width / 2, ncy = N.y + N.height / 2;
        // Size scales the frame about its centre; the expanded rect scales with it
        const qx = (ncx + (E.x - ncx) * sx), qy = (ncy + (E.y - ncy) * sy);
        const shift = { value1: U.x - qx, value2: U.y - qy };
        const quad = [U.x, U.y, U.width, U.height];
        const borders = w.hasDecoration
            ? [C.x - N.x, C.y - N.y, N.x + N.width - (C.x + C.width), N.y + N.height - (C.y + C.height)]
            : [0, 0, 0, 0];
        const fullOrMax = w.fullScreen || (N.width >= effects.virtualScreenGeometry.width - 2);
        // fullScreenChanged fires AFTER this geometry change: un-full-screen = the frame was full screen-sized before
        const vs = effects.virtualScreenGeometry;
        const fsNow = w.fullScreen || (!w.hasDecoration && N.width >= vs.width - 2 && N.height >= vs.height - 2);
        const wasFs = w.zoomLastFs === true; w.zoomLastFs = fsNow;
        setUniform(s.id, "quad", quad);
        const fadeIn = reduce || (this.maxB && !fsNow && !wasFs);
        setUniform(s.id, "fadeIn", fadeIn ? 1.0 : 0.0);
        setUniform(s.id, "src", [E.x, E.y, E.width, E.height]);
        setUniform(s.id, "flipY", 1.0); // KWin 6.8 nested: texcoord y up (measured R1G2 run 2)
        setUniform(s.id, "oldR", [from.x, from.y, from.width, from.height]);
        setUniform(s.id, "newR", [N.x, N.y, N.width, N.height]);
        setUniform(s.id, "borders", borders);
        setUniform(s.id, "drawn", [0, 0]); // Wayland: frame geometry changes only once the app committed its new size
        setUniform(s.id, "zones", [110, 110, Math.min(220, N.width / 4), 110]);
        setUniform(s.id, "radius", fullOrMax ? 0.0 : 4.0);
        setUniform(s.id, "debug", 0.0);
        console.log("skeuopear_zoom: from=" + JSON.stringify(from) + " to=" + JSON.stringify([N.x, N.y, N.width, N.height])
            + " E=" + JSON.stringify([E.x, E.y, E.width, E.height]) + " borders=" + JSON.stringify(borders)
            + " shader=" + s.id);
        const fsMove = fsNow || wasFs || Date.now() < (w.zoomFsUntil || 0);
        // curves (D4/alone.5, SPACES1): full screen eases in and out like Genie (InOutSine); maximise/tile start fast (OutCubic)
        const curve = (fsMove || reduce) ? QEasingCurve.InOutSine : QEasingCurve.OutCubic;
        const dur = reduce ? this.fadeDuration : fsMove ? this.fsDuration
            : (N.width * N.height >= from.width * from.height ? this.duration : this.shrinkDuration);
        if (this.slideOnMax && !fsNow && !wasFs) this.slideOthers(w, N.width * N.height > from.width * from.height);
        console.log("skeuopear_zoom: dur " + dur + " curve=" + (curve === QEasingCurve.InOutSine ? "InOutSine" : "OutCubic") + " fsNow=" + fsNow + " wasFs=" + wasFs + " fadeIn=" + fadeIn + " reduce=" + reduce);
        w.zoomFrom = from; w.zoomTo = { x: N.x, y: N.y, width: N.width, height: N.height }; w.zoomStart = Date.now(); w.zoomDur = dur;
        const animations = [
            { type: Effect.Size, from: hold, to: hold },
            { type: Effect.Translation, from: shift, to: shift },
            { type: Effect.ShaderUniform, fragmentShader: s.id, uniform: "progress", from: 0.0, to: 1.0, curve: curve }
        ];
        // Reduce Motion, entering full screen: the window fades in while the others fade out (a cross-fade, no cut)
        if (reduce && fsNow && !wasFs) animations.push({ type: Effect.Opacity, from: 0.0, to: 1.0, curve: QEasingCurve.InOutSine });
        w.zoomAnim = animate({ window: w, duration: dur, animations: animations });
    }

    ended(w) {
        for (const s of this.pool) if (s.window === w) s.window = null;
        delete w.zoomAnim;
    }
}

new Zoom();
