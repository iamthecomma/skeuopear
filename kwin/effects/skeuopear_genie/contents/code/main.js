/*
    Skeuopear Genie (started in the R1G motion lab) — JS + GLSL, no C++.
    SPDX-License-Identifier: GPL-3.0-or-later

    How: while the genie runs, the window's quad is held (Size + Translation, from == to) at the bounding
    box of window + icon; a fragment shader (genie.frag) maps each screen point back into the original
    window texture along a funnel, so nothing is stretched by the quad itself. Uniforms are per shader,
    not per window, so a small pool of shader instances lets several windows genie at once.
*/
"use strict";

const POOL = 4;
const DEBUG = false;

class Genie {
    // durations read at each animation start, so a global speed change (AnimationDurationFactor) applies at once (R2K try desk)
    get duration() { return animationTime(320); }
    get restoreDuration() { return animationTime(264); }
    // Reduce Motion (D4/alone.4, MOTION1): skeuopearrc [Motion] ReduceMotion, mirrored into kwinrc [Effect-skeuopear_genie]
    // by /usr/libexec/skeuopear/motion-sync (KWin's reconfigureEffect makes it live); read at every start
    get reduce() { return effect.readConfig("ReduceMotion", false) === true; }
    get fadeDuration() { return animationTime(150); }

    constructor() {
        // FINAL: classic 400/330 ms x0.8;
        this.pool = [];
        const traits = Effect.MapTexture | Effect.Modulate | Effect.AdjustSaturation;
        for (let i = 0; i < POOL; i++) {
            const id = effect.addFragmentShader(traits, "genie.frag");
            this.pool.push({ id: id, window: null });
        }
        console.log("skeuopear_genie: shaders " + JSON.stringify(this.pool.map(s => s.id)) + " traits " + traits);
        effect.animationEnded.connect(this.ended.bind(this));
        // Plasma 6: no effects.windowMinimized; per-window minimizedChanged (as stock squash)
        const manage = w => w.minimizedChanged.connect(() => this.start(w, w.minimized));
        effects.windowAdded.connect(manage);
        for (const w of effects.stackingOrder) manage(w);
    }

    iconRect(w) {
        const r = w.iconGeometry;
        if (r.width > 0 && r.height > 0) return { x: r.x, y: r.y, width: r.width, height: r.height };
        // no Dock icon known (nested test, or no task manager): a 64 px target at the bottom centre
        const s = effects.virtualScreenGeometry;
        return { x: s.x + s.width / 2 - 32, y: s.y + s.height - 72, width: 64, height: 64 };
    }

    side(win, icon) {
        // which side of the window the icon lies on: 0 below, 1 left, 2 right, 3 above
        const dx = (icon.x + icon.width / 2) - (win.x + win.width / 2);
        const dy = (icon.y + icon.height / 2) - (win.y + win.height / 2);
        if (icon.y >= win.y + win.height - 1 || (Math.abs(dy) >= Math.abs(dx) && dy > 0)) return 0;
        if (Math.abs(dx) > Math.abs(dy)) return dx < 0 ? 1 : 2;
        return dy > 0 ? 0 : 3;
    }

    slot(w) {
        let s = this.pool.find(p => p.window === w) || this.pool.find(p => p.window === null);
        if (!s) return null;
        s.window = w;
        return s;
    }

    start(w, minimizing) {
        if (effects.hasActiveFullScreenEffect || !w.visible && !minimizing) {
            // fall through: unminimize arrives while not yet visible; we still animate
        }
        if (w.genieAnim) { cancel(w.genieAnim); delete w.genieAnim; }
        if (this.reduce) {
            // Reduce Motion: no funnel, the window fades out where it stands (and back in on restore), 150 ms
            console.log("skeuopear_genie: " + (minimizing ? "min" : "unmin") + " reduce motion: fade " + this.fadeDuration);
            w.genieAnim = animate({ window: w, duration: this.fadeDuration, keepAlive: false,
                animations: [{ type: Effect.Opacity, from: minimizing ? 1.0 : 0.0, to: minimizing ? 0.0 : 1.0, curve: QEasingCurve.InOutSine }] });
            return;
        }
        const s = this.slot(w);
        if (!s) return;
        const W = w.geometry, E = w.expandedGeometry, I = this.iconRect(w);
        const bx = Math.min(W.x, I.x), by = Math.min(W.y, I.y);
        const B = { x: bx, y: by, width: Math.max(W.x + W.width, I.x + I.width) - bx, height: Math.max(W.y + W.height, I.y + I.height) - by };
        const sx = B.width / W.width, sy = B.height / W.height;
        const cx = W.x + W.width / 2, cy = W.y + W.height / 2;
        const bcx = B.x + B.width / 2, bcy = B.y + B.height / 2;
        // where the (shadow-expanded) texture quad lands once the frame is held at B
        const quad = [bcx + (E.x - cx) * sx, bcy + (E.y - cy) * sy, E.width * sx, E.height * sy];
        setUniform(s.id, "quad", quad);
        setUniform(s.id, "src", [E.x, E.y, E.width, E.height]);
        setUniform(s.id, "flipY", 1.0); // KWin 6.8 nested: texcoord y up (measured R1G2 run 2)
        setUniform(s.id, "win", [W.x, W.y, W.width, W.height]);
        setUniform(s.id, "icon", [I.x, I.y, I.width, I.height]);
        setUniform(s.id, "side", this.side(W, I));
        setUniform(s.id, "debug", DEBUG ? 1.0 : 0.0);
        console.log("skeuopear_genie: " + (minimizing ? "min" : "unmin") + " W=" + JSON.stringify([W.x, W.y, W.width, W.height])
            + " E=" + JSON.stringify([E.x, E.y, E.width, E.height]) + " I=" + JSON.stringify(I) + " quad=" + JSON.stringify(quad)
            + " side=" + this.side(W, I) + " shader=" + s.id);
        const hold = { value1: B.width, value2: B.height };
        const shift = { value1: bcx - cx, value2: bcy - cy };
        w.genieAnim = animate({
            window: w,
            duration: minimizing ? this.duration : this.restoreDuration,
            keepAlive: false,
            animations: [
                { type: Effect.Size, from: hold, to: hold },
                { type: Effect.Translation, from: shift, to: shift },
                {
                    type: Effect.ShaderUniform, fragmentShader: s.id, uniform: "progress",
                    from: minimizing ? 0.0 : 1.0, to: minimizing ? 1.0 : 0.0,
                    curve: QEasingCurve.InOutSine  // Mac ease-in-out (cubic-bezier .42,0,.58,1) both ways
                }
            ]
        });
    }

    ended(w) {
        for (const s of this.pool) if (s.window === w) s.window = null;
        delete w.genieAnim;
    }
}

new Genie();
