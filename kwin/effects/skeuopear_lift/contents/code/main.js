/*
    Skeuopear Lift + Sheet (started in the R1G motion lab). SPDX-License-Identifier: GPL-3.0-or-later
    Lift  — normal windows/dialogs open by rising 14 px into place from 95 % (uniform scale: aspect kept,
            nothing stretched) and close by settling 8 px down; JS only, no shader.
    Sheet — modal dialogs slide down out from under the parent's title bar (sheet.frag: translation + clip,
            contents at scale 1) and slide back up when closed.
*/
"use strict";

class Lift {
    constructor() {
        this.load();
        this.sheet = effect.addFragmentShader(Effect.MapTexture | Effect.Modulate | Effect.AdjustSaturation, "sheet.frag");
        effect.configChanged.connect(this.load.bind(this));
        effects.windowAdded.connect(this.added.bind(this));
        effects.windowClosed.connect(this.closed.bind(this));
    }
    // durations read at each animation start, so a global speed change (AnimationDurationFactor) applies at once (R2K try desk)
    load() { }
    get inT() { return animationTime(230); }
    get outT() { return animationTime(170); }
    get sheetT() { return animationTime(300); }

    // Reduce Motion (MOTION1, kwinrc [Effect-skeuopear_lift] ReduceMotion via motion-sync): no lift, no sheet; stock
    // scale's open/close (a 150 ms fade under Reduce Motion) is all that plays
    eligible(w) { return (w.normalWindow || w.dialog) && w.visible && !w.skipsCloseAnimation && effect.readConfig("ReduceMotion", false) !== true; }
    isSheet(w) { return w.modal && w.transientFor; }

    added(w) {
        if (effects.hasActiveFullScreenEffect || !this.eligible(w) || effect.isGrabbed(w, Effect.WindowAddedGrabRole)) return;
        if (this.isSheet(w)) return this.slide(w, true);
        w.liftAnim = animate({
            window: w, duration: this.inT, curve: QEasingCurve.OutCubic,
            animations: [
                { type: Effect.Scale, from: 0.95 },
                { type: Effect.Translation, from: { value1: 0, value2: 14 }, to: { value1: 0, value2: 0 } },
                { type: Effect.Opacity, from: 0 }
            ]
        });
    }

    closed(w) {
        if (effects.hasActiveFullScreenEffect || !this.eligible(w) || effect.isGrabbed(w, Effect.WindowClosedGrabRole)) return;
        if (w.liftAnim) { cancel(w.liftAnim); delete w.liftAnim; }
        if (this.isSheet(w)) return this.slide(w, false);
        animate({
            window: w, duration: this.outT, curve: QEasingCurve.InCubic,
            animations: [
                { type: Effect.Scale, to: 0.97 },
                { type: Effect.Translation, from: { value1: 0, value2: 0 }, to: { value1: 0, value2: 8 } },
                { type: Effect.Opacity, to: 0 }
            ]
        });
    }

    slide(w, opening) {
        // one shader for all sheets: a second sheet within 300 ms reuses the uniforms (lab limit, see R1G.md)
        const E = w.expandedGeometry, W = w.geometry;
        setUniform(this.sheet, "src", [E.x, E.y, E.width, E.height]);
        setUniform(this.sheet, "flipY", 1.0); // KWin 6.8 nested: texcoord y up (measured R1G2 run 2)
        setUniform(this.sheet, "win", [W.x, W.y, W.width, W.height]);
        console.log("skeuopear_lift: sheet " + (opening ? "open" : "close") + " W=" + JSON.stringify([W.x, W.y, W.width, W.height]));
        animate({
            window: w, duration: this.sheetT,
            animations: [{
                type: Effect.ShaderUniform, fragmentShader: this.sheet, uniform: "progress",
                from: opening ? 0.0 : 1.0, to: opening ? 1.0 : 0.0,
                curve: opening ? QEasingCurve.OutCubic : QEasingCurve.InCubic
            }]
        });
    }
}

new Lift();
