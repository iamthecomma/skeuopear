/*
    Skeuopear Zoom (R1G motion lab) — maximise, full screen and tiling without stretching. JS + GLSL, no C++.
    SPDX-License-Identifier: GPL-3.0-or-later

    Any frame change that is not an interactive move/resize and changes the size (maximise, restore, full
    screen, quick tile, scripted resize) animates the frame from the old rect to the new one; zoom.frag
    draws the NEW window texture inside the moving rect as a smart nine-slice with contents at scale 1
    (RULES 2026-12-12: never stretch contents, not even while the app has not drawn its new size).
*/
"use strict";

const POOL = 4;

class Zoom {
    constructor() {
        // RUN 1 FINAL (user 2026-12-15), speed x0.8: maximise B 250/220 ms -> 200/176; full screen A 420 -> 336 ms
        this.duration = animationTime(200); this.shrinkDuration = animationTime(176); this.fsDuration = animationTime(336);
        this.fade = effect.readConfig("CrossFade", false);
        this.maxB = effect.readConfig("MaximiseFadeIn", true);
        this.slideOnMax = effect.readConfig("DebugSlideOnMax", false); // lab only: same slide-away on maximise/restore  // B' shader-only: bar + app background, new layout fades in (FINAL maximise B)  // OFF: CrossFadePrevious bypasses zoom.frag and magnifies the old snapshot (R1G2 run 5) -> B needs C++
        this.pool = [];
        const traits = Effect.MapTexture | Effect.Modulate | Effect.AdjustSaturation;
        for (let i = 0; i < POOL; i++) this.pool.push({ id: effect.addFragmentShader(traits, "zoom.frag"), window: null });
        console.log("r1g_zoom: shaders " + JSON.stringify(this.pool.map(s => s.id)));
        effect.configChanged.connect(() => { this.duration = animationTime(200); this.shrinkDuration = animationTime(176); this.fsDuration = animationTime(336); });
        effect.animationEnded.connect(this.ended.bind(this));
        effects.windowAdded.connect(this.manage.bind(this));
        for (const w of effects.stackingOrder) this.manage(w);
    }

    manage(w) {
        this.expanded(w, w.geometry); // seed the shadow margins
        w.windowStartUserMovedResized.connect(w => { w.zoomUser = true; });
        w.windowFinishUserMovedResized.connect(w => { w.zoomUser = false; });
        w.windowFrameGeometryChanged.connect(this.changed.bind(this));
        w.windowMaximizedStateAboutToChange.connect(this.maxAbout.bind(this));
        w.windowFullScreenChanged.connect(this.fsChanged.bind(this));
    }

    maxAbout(w) {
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
        const X = -0.35 * effects.virtualScreenGeometry.width;
        let n = 0;
        for (const o of effects.stackingOrder) {
            const info = o.caption + " vis=" + o.visible + " min=" + o.minimized + " cur=" + o.onCurrentDesktop + "/" + this.onCurrent(o)
                + " normal=" + o.normalWindow + " desk=" + o.desktopWindow + " dock=" + o.dock;
            if (o === w || o.minimized || o.desktopWindow || o.dock || !this.onCurrent(o)) { console.log("r1g_zoom: fs skip " + info); continue; }
            if (!o.normalWindow && !o.dialog && !o.utility) { console.log("r1g_zoom: fs skip " + info); continue; }
            if (o.zoomFsAnim) cancel(o.zoomFsAnim);
            o.zoomFsAnim = animate({ window: o, duration: this.fsDuration, keepAlive: false, animations: [
                { type: Effect.Translation, from: { value1: on ? 0 : X, value2: 0 }, to: { value1: on ? X : 0, value2: 0 }, curve: QEasingCurve.OutCubic },
                { type: Effect.Opacity, from: on ? 1.0 : 0.0, to: on ? 0.0 : 1.0, curve: QEasingCurve.OutCubic }] });
            console.log("r1g_zoom: fs slide " + info + " anim=" + o.zoomFsAnim); n++;
        }
        console.log("r1g_zoom: fullscreen " + on + " slid " + n);
    }

    expanded(w, N) {
        // KWin 6.8.4 reports a STALE expanded size right after un-full-screen (x/y new, size = full screen frame + shadow:
        // E=[-5,27,1410,930] for a 500x350 frame, R1G3 fsdbg3) -> quad held too small, title bar cut. Rebuild the size from
        // the shadow margins last seen consistent (left/top from the new x/y; right/bottom stored, else = left/top + 24).
        const g = w.expandedGeometry;
        const E = { x: g.x, y: g.y, width: g.width, height: g.height };
        const mL = N.x - E.x, mT = N.y - E.y, mR = E.x + E.width - (N.x + N.width), mB = E.y + E.height - (N.y + N.height);
        const ok = v => v >= 0 && v <= 150;
        if (ok(mL) && ok(mT) && ok(mR) && ok(mB)) { if (mL + mT + mR + mB > 0) w.zoomMargins = [mL, mT, mR, mB]; return E; }
        const m = (w.zoomMargins && ok(mL) && ok(mT)) ? [mL, mT, w.zoomMargins[2], w.zoomMargins[3]]
                : ok(mL) && ok(mT) ? [mL, mT, mL, mT + 24] : [0, 0, 0, 0];
        const R = { x: N.x - m[0], y: N.y - m[1], width: N.width + m[0] + m[2], height: N.height + m[1] + m[3] };
        console.log("r1g_zoom: stale expandedGeometry " + JSON.stringify([E.x, E.y, E.width, E.height]) + " -> " + JSON.stringify([R.x, R.y, R.width, R.height]));
        return R;
    }

    slot(w) {
        const s = this.pool.find(p => p.window === w) || this.pool.find(p => p.window === null);
        if (s) s.window = w;
        return s;
    }

    changed(w, old) {
        const N = w.geometry;
        if (w.zoomUser || !w.visible || w.minimized || old.width < 2 || old.height < 2) return;
        if (Math.abs(N.width - old.width) < 2 && Math.abs(N.height - old.height) < 2) return; // moves only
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
        const s = this.slot(w);
        if (!s) return;
        const cr = w.contentsRect; // 6.8.4 EffectWindow: no clientGeometry/bufferGeometry
        const E = this.expanded(w, N);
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
        setUniform(s.id, "fadeIn", (this.maxB && !fsNow && !wasFs) ? 1.0 : 0.0);
        setUniform(s.id, "src", [E.x, E.y, E.width, E.height]);
        setUniform(s.id, "flipY", 1.0); // KWin 6.8 nested: texcoord y up (measured R1G2 run 2)
        setUniform(s.id, "oldR", [from.x, from.y, from.width, from.height]);
        setUniform(s.id, "newR", [N.x, N.y, N.width, N.height]);
        setUniform(s.id, "borders", borders);
        setUniform(s.id, "drawn", [0, 0]); // Wayland: frame geometry changes only once the app committed its new size
        setUniform(s.id, "zones", [110, 110, Math.min(220, N.width / 4), 110]);
        setUniform(s.id, "radius", fullOrMax ? 0.0 : 4.0);
        setUniform(s.id, "debug", 0.0);
        console.log("r1g_zoom: from=" + JSON.stringify(from) + " to=" + JSON.stringify([N.x, N.y, N.width, N.height])
            + " E=" + JSON.stringify([E.x, E.y, E.width, E.height]) + " borders=" + JSON.stringify(borders)
            + " shader=" + s.id);
        const dur = (fsNow || wasFs || Date.now() < (w.zoomFsUntil || 0)) ? this.fsDuration
            : (N.width * N.height >= from.width * from.height ? this.duration : this.shrinkDuration);
        if (this.slideOnMax && !fsNow && !wasFs) this.slideOthers(w, N.width * N.height > from.width * from.height);
        console.log("r1g_zoom: dur " + dur + " fsNow=" + fsNow + " wasFs=" + wasFs + " fadeIn=" + (this.maxB && !fsNow && !wasFs));
        w.zoomFrom = from; w.zoomTo = { x: N.x, y: N.y, width: N.width, height: N.height }; w.zoomStart = Date.now(); w.zoomDur = dur;
        w.zoomAnim = animate({
            window: w,
            duration: dur,
            animations: [
                { type: Effect.Size, from: hold, to: hold },
                { type: Effect.Translation, from: shift, to: shift },
                { type: Effect.ShaderUniform, fragmentShader: s.id, uniform: "progress", from: 0.0, to: 1.0, curve: QEasingCurve.OutCubic }
            ]
        });
    }

    ended(w) {
        for (const s of this.pool) if (s.window === w) s.window = null;
        delete w.zoomAnim;
    }
}

new Zoom();
