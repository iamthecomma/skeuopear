.pragma library
// Launchpad 'table and cloth' — stone physics (R1LP 2026-12-15). Plain JS: runs in QML (macdock) as is.
// Units: px, seconds (DESIGN time = Mac x1; the scene plays it at speed 0.8 -> every duration x0.8, which is the same
// physics with g x 1.56). Scale: 1 m = 4480 px (13" screen, 1280 px ~ 28.6 cm), g = 9.81 m/s^2.
//
// Model per stone: a disc on the cloth. Coulomb friction: it STICKS while the cloth's acceleration is below mu_s*g and
// SLIDES (deceleration mu_k*g against the relative velocity) otherwise; sliding spins it a little (curling-like, stops
// with the slide). Stones collide as equal discs (restitution 0.4, positional fix). Each stone has its own mu (stone
// and felt vary). Nothing is hand-animated: the end layout is hit by SHOOTING — run the sim, move each stone's start by
// its end error, repeat — so the real grid is where friction leaves them. Residual is measured and reported.

var G = 44000;              // px/s^2
var R = 44;                 // stone radius
var DT = 1 / 800;          // integration step
var SAMPLE = 1 / 400;       // recorded track step

function rng(seed) { var s = seed >>> 0; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

// ---- cloth: leading edge y(t) (px, screen). Pulled down: accel A1 to VMAX, cruise, brake A2 (stones stick: A2 < mu_s g)
// down to VSTOP, then it stops dead against the rail -> stones slide on. Close = pulled up hard (stones lag).
function clothProfile(p) {
    var y0 = p.y0, y1 = p.y1, A1 = p.a1, VMAX = p.vmax, A2 = p.a2, VSTOP = p.vstop;
    var t1 = VMAX / A1, d1 = VMAX * VMAX / (2 * A1);
    var t3 = (VMAX - VSTOP) / A2, d3 = (VMAX * VMAX - VSTOP * VSTOP) / (2 * A2);
    var d2 = (y1 - y0) - d1 - d3, t2 = d2 / VMAX;
    return {
        start: p.start, end: p.start + t1 + t2 + t3,
        y: function (t) {
            var u = t - p.start;
            if (u <= 0) return y0;
            if (u < t1) return y0 + 0.5 * A1 * u * u;
            u -= t1; if (u < t2) return y0 + d1 + VMAX * u;
            u -= t2; if (u < t3) return y0 + d1 + d2 + VMAX * u - 0.5 * A2 * u * u;
            return y1;
        },
        v: function (t) {
            var u = t - p.start;
            if (u <= 0) return 0;
            if (u < t1) return A1 * u;
            u -= t1; if (u < t2) return VMAX;
            u -= t2; if (u < t3) return VMAX - A2 * u;
            return 0;
        }
    };
}

function clothUp(p) {   // close: from rest, accel up (negative y) until gone
    return {
        start: p.start, end: p.start + Math.sqrt(2 * (p.y0 + 40) / p.a1) + 0.05,
        y: function (t) { var u = Math.max(0, t - p.start); var v = Math.min(p.a1 * u, p.vmax);
            var tu = p.vmax / p.a1; return u < tu ? p.y0 - 0.5 * p.a1 * u * u : p.y0 - (0.5 * p.a1 * tu * tu + p.vmax * (u - tu)); },
        v: function (t) { var u = Math.max(0, t - p.start); return -Math.min(p.a1 * u, p.vmax); }
    };
}

// ---- one simulation run. stones: [{x,y,vx,vy,th,mu,spin,launch,onCloth}] (positions screen px at t=0)
// mode 'ride': stones sit on the moving cloth from t=0. mode 'throw': cloth already still; stone i appears at
// stones[i].launch with its (vx,vy) and is a ghost (no collisions) for EMERGE s while it leaves the Dock icon.
var EMERGE = 0.06;
var lastHits = 0;          // collisions (approaching contacts) in the last simulate()

function simulate(stones, cloth, tEnd, mode) {
    var n = stones.length, i, j, s;
    var st = [];
    for (i = 0; i < n; i++) {
        s = stones[i];
        st.push({ x: s.x, y: s.y, vx: s.vx || 0, vy: s.vy || 0, th: s.th || 0, mu: s.mu, spin: s.spin,
                  launch: s.launch || 0, stuck: mode === 'ride', rest: -1, track: [] });
    }
    var steps = Math.ceil(tEnd / DT), every = Math.round(SAMPLE / DT);
    var vcPrev = cloth.v(0); lastHits = 0;
    for (var k = 0; k <= steps; k++) {
        var t = k * DT, vc = cloth.v(t), ac = (vc - vcPrev) / DT; vcPrev = vc;
        for (i = 0; i < n; i++) {
            s = st[i];
            if (k % every === 0) s.track.push(s.x, s.y, s.th);
            if (mode === 'throw' && t < s.launch) continue;
            var muK = s.mu, muS = s.mu * 1.25, rvx = s.vx, rvy = s.vy - vc, rv = Math.hypot(rvx, rvy);
            if (s.stuck) {
                if (Math.abs(ac) <= muS * G) { s.vx = 0; s.vy = vc; }
                else { s.stuck = false; s.vy = vc - ac * DT; }      // cloth leaves it behind: starts sliding
            } else {
                if (rv < 1e-3) { s.stuck = true; s.vx = 0; s.vy = vc; }
                else {
                    var dv = muK * G * DT;
                    if (dv >= rv) { s.vx = 0; s.vy = vc; s.stuck = true; }
                    else { s.vx -= rvx / rv * dv; s.vy -= rvy / rv * dv; }
                    s.th += s.spin * rv / R * DT;                     // curling-like spin, stops with the slide
                }
            }
            s.x += s.vx * DT; s.y += s.vy * DT;
            if (s.stuck && vc === 0 && t >= cloth.end && s.rest < 0) s.rest = t;
        }
        // collisions (equal discs), skip ghosts and resting pairs
        for (i = 0; i < n; i++) {
            var a = st[i]; if (mode === 'throw' && t < a.launch + EMERGE) continue;
            for (j = i + 1; j < n; j++) {
                var b = st[j]; if (mode === 'throw' && t < b.launch + EMERGE) continue;
                if (a.stuck && b.stuck) continue;             // both riding/resting: their gap cannot change
                var dx = b.x - a.x, dy = b.y - a.y; if (dx > 2 * R || dx < -2 * R || dy > 2 * R || dy < -2 * R) continue;
                var d = Math.hypot(dx, dy); if (d >= 2 * R || d === 0) continue;
                var nx = dx / d, ny = dy / d, vn = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny;
                if (vn < 0) {
                    var jimp = -(1 + 0.4) * vn / 2; lastHits++;
                    a.vx -= jimp * nx; a.vy -= jimp * ny; b.vx += jimp * nx; b.vy += jimp * ny;
                    a.stuck = b.stuck = false; a.rest = b.rest = -1;
                }
                var push = Math.min((2 * R - d) / 2, 1.5);    // overlap resolved over a few steps, never a jump
                a.x -= nx * push; a.y -= ny * push; b.x += nx * push; b.y += ny * push;
            }
        }
    }
    return st;
}

// ---- shooting: move each start (ride) or aim (throw) by its end error until the stones END on the grid.
function solve(grid, cloth, tEnd, mode, opt) {
    var n = grid.length, r = rng(opt.seed || 7), i, stones = [];
    for (i = 0; i < n; i++) {
        var mu = opt.muMin + (opt.muMax - opt.muMin) * r(), spin = (r() - 0.5) * 2 * opt.spin;
        if (mode === 'ride') stones.push({ x: grid[i].x, y: grid[i].y - (opt.travel), mu: mu, spin: spin });
        else stones.push({ x: opt.dock.x, y: opt.dock.y, mu: mu, spin: spin, launch: opt.launch[i] });
    }
    var aim = grid.map(function (g) { return { x: g.x, y: g.y }; });
    function setThrow(s, a) {
        var dx = a.x - s.x, dy = a.y - s.y, d = Math.hypot(dx, dy), v = Math.sqrt(2 * s.mu * G * d);
        s.vx = dx / d * v; s.vy = dy / d * v;
    }
    if (mode === 'throw') for (i = 0; i < n; i++) setThrow(stones[i], aim[i]);
    var res, err = 0, it;
    for (it = 0; it < (opt.iters || 8); it++) {
        res = simulate(stones, cloth, tEnd, mode);
        err = 0;
        for (i = 0; i < n; i++) {
            var ex = res[i].x - grid[i].x, ey = res[i].y - grid[i].y; err = Math.max(err, Math.hypot(ex, ey));
            if (mode === 'ride') { stones[i].x -= ex; stones[i].y -= ey; }
            else { aim[i].x -= ex; aim[i].y -= ey; setThrow(stones[i], aim[i]); }
            stones[i].th = (stones[i].th || 0) - res[i].th;           // end upright
        }
        if (err < 0.25) break;
    }
    res = simulate(stones, cloth, tEnd, mode);
    var maxErr = 0, rot = 0;
    for (i = 0; i < n; i++) { maxErr = Math.max(maxErr, Math.hypot(res[i].x - grid[i].x, res[i].y - grid[i].y));
        rot = Math.max(rot, Math.abs(res[i].th)); }
    return { tracks: res, iterations: it + 1, maxErr: maxErr, maxRot: rot };
}

// sample a track (with a last-60-ms snap of any residual, reported as maxErr)
function at(track, t, gx, gy, snapFrom) {
    var k = t / SAMPLE, i = Math.floor(k), n = track.length / 3 - 1;
    if (i >= n) { i = n; k = n; }
    if (i < 0) { i = 0; k = 0; }
    var f = Math.min(1, k - i), j = Math.min(i + 1, n);
    var x = track[3 * i] + (track[3 * j] - track[3 * i]) * f, y = track[3 * i + 1] + (track[3 * j + 1] - track[3 * i + 1]) * f,
        th = track[3 * i + 2] + (track[3 * j + 2] - track[3 * i + 2]) * f;
    if (snapFrom !== undefined && t > snapFrom) {
        var s = Math.min(1, (t - snapFrom) / 0.06), ex = track[3 * n] - gx, ey = track[3 * n + 1] - gy;
        x -= ex * s; y -= ey * s; th -= track[3 * n + 2] * s;
    }
    return { x: x, y: y, th: th };
}
