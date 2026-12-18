/*
    Skeuopear Fold (started in the R1G motion lab) — close animation, JS + GLSL. SPDX-License-Identifier: GPL-3.0-or-later
    The quad is held 30 % larger (about the frame centre) so the perspective-widened flap has room.
*/
"use strict";

class Fold {
    // durations read at each animation start, so a global speed change (AnimationDurationFactor) applies at once (R2K try desk)
    get duration() { return animationTime(480); }

    constructor() {
        this.pool = [];
        for (let i = 0; i < 4; i++) this.pool.push({ id: effect.addFragmentShader(Effect.MapTexture | Effect.Modulate | Effect.AdjustSaturation, "fold.frag"), window: null });
        effect.animationEnded.connect(w => { for (const s of this.pool) if (s.window === w) s.window = null; });
        effects.windowClosed.connect(this.closed.bind(this));
    }
    closed(w) {
        if (effects.hasActiveFullScreenEffect || !(w.normalWindow) || !w.visible || w.skipsCloseAnimation) return;
        if (effect.isGrabbed(w, Effect.WindowClosedGrabRole)) return;
        // Reduce Motion (MOTION1, kwinrc [Effect-skeuopear_fold] ReduceMotion via motion-sync): no fold; stock scale's
        // close (a 150 ms fade under Reduce Motion) is all that plays
        if (effect.readConfig("ReduceMotion", false) === true) return;
        const s = this.pool.find(p => p.window === null);
        if (!s) return;
        s.window = w;
        const W = w.geometry, E = w.expandedGeometry, k = 1.3;
        const cx = W.x + W.width / 2, cy = W.y + W.height / 2;
        setUniform(s.id, "quad", [cx + (E.x - cx) * k, cy + (E.y - cy) * k, E.width * k, E.height * k]);
        setUniform(s.id, "src", [E.x, E.y, E.width, E.height]);
        setUniform(s.id, "flipY", 1.0); // KWin 6.8 nested: texcoord y up (measured R1G2 run 2)
        setUniform(s.id, "win", [W.x, W.y, W.width, W.height]);
        const hold = { value1: W.width * k, value2: W.height * k };
        animate({
            window: w, duration: this.duration,
            animations: [
                { type: Effect.Size, from: hold, to: hold },
                { type: Effect.ShaderUniform, fragmentShader: s.id, uniform: "progress", from: 0.0, to: 1.0, curve: QEasingCurve.InOutQuad }
            ]
        });
    }
}

new Fold();
