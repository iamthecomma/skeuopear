// Skeuopear tiler: pure layout maths (no KWin objects). A layout turns n windows into a binary split tree:
//   leaf  = { win: i }                         (i = index in the space's window order)
//   split = { dir: 1 (side by side) | 2 (stacked), ratio: 0..1, a: node, b: node }   a = left/top
// rects(tree, R) gives every window's rectangle inside R (relative 0..1 coordinates), for previews and hit tests.
.pragma library

var NAMES = ["grid", "dwindle", "columns"];
var ALIASES = { "grid-spiral": "grid" };       // RUN 1 name, still read from old configs
function canonical(name) { name = ALIASES[name] || name; return NAMES.indexOf(name) >= 0 ? name : "grid"; }

function leaf(i) { return { win: i }; }
function split(dir, ratio, a, b) { return { dir: dir, ratio: ratio, a: a, b: b }; }

// Replace the leaf holding window `i` by `fn(leaf)`.
function replaceLeaf(node, i, fn) {
    if (node.win !== undefined) return node.win === i ? fn(node) : node;
    node.a = replaceLeaf(node.a, i, fn); node.b = replaceLeaf(node.b, i, fn); return node;
}

function rects(node, R, out) {
    out = out || {};
    if (node.win !== undefined) { out[node.win] = R; return out; }
    var ra, rb;
    if (node.dir === 1) {
        ra = { x: R.x, y: R.y, width: R.width * node.ratio, height: R.height };
        rb = { x: R.x + ra.width, y: R.y, width: R.width - ra.width, height: R.height };
    } else {
        ra = { x: R.x, y: R.y, width: R.width, height: R.height * node.ratio };
        rb = { x: R.x, y: R.y + ra.height, width: R.width, height: R.height - ra.height };
    }
    rects(node.a, ra, out); rects(node.b, rb, out); return out;
}

// Split window k-1's tile for window k along its longer side; the new window takes the half nearer the screen
// centre (so tiles wind inwards: a spiral). `aspect` = screen width / height, to compare sides in pixels.
function spiralStep(tree, k, aspect) {
    var r = rects(tree, { x: 0, y: 0, width: 1, height: 1 })[k - 1];
    var wide = r.width * aspect >= r.height;
    var dir = wide ? 1 : 2;
    var newFirst = wide ? (r.x + r.width / 2 > 0.5) : (r.y + r.height / 2 > 0.5); // tile right/below centre → new goes left/up
    return replaceLeaf(tree, k - 1, function () {
        return newFirst ? split(dir, 0.5, leaf(k), leaf(k - 1)) : split(dir, 0.5, leaf(k - 1), leaf(k));
    });
}

// User's pick (pack D3 + review 2, R2-7t): 1 full · 2 halves · 3 left + right stacked · 4 = 2x2 with the 4th under
// the 1st · 5th and 6th split the BOTTOM quarters in half at the middle of their X axis (side by side), bottom-left
// first, the new window on the right half · (7th and 8th, only when glued by hand: the top quarters the same way) ·
// beyond that a spiral inside the last tile. Automatic placement stops at `maxTiled` (6): the 7th opens floating.
function gridSpiral(n, aspect) {
    if (n <= 0) return null;
    if (n === 1) return leaf(0);
    if (n === 2) return split(1, 0.5, leaf(0), leaf(1));
    if (n === 3) return split(1, 0.5, leaf(0), split(2, 0.5, leaf(1), leaf(2)));
    // quarters: top-left 0, bottom-left 3, top-right 1, bottom-right 2; halving order bottom-left, bottom-right,
    // top-left, top-right (new window k on the right half of that quarter)
    function q(i, extra) { return extra === undefined ? leaf(i) : split(1, 0.5, leaf(i), leaf(extra)); }
    var ex = {};
    var order = [3, 2, 0, 1];
    for (var k = 4; k < Math.min(n, 8); k++) ex[order[k - 4]] = k;
    var t = split(1, 0.5, split(2, 0.5, q(0, ex[0]), q(3, ex[3])), split(2, 0.5, q(1, ex[1]), q(2, ex[2])));
    for (var m = 8; m < n; m++) t = spiralStep(t, m, aspect);
    return t;
}

// Classic dwindle from the 1st window: each new one halves the previous tile (longer side), new one right/below.
function dwindle(n, aspect) {
    if (n <= 0) return null;
    var t = leaf(0);
    for (var k = 1; k < n; k++) {
        var r = rects(t, { x: 0, y: 0, width: 1, height: 1 })[k - 1];
        var dir = (r.width * aspect >= r.height) ? 1 : 2;
        t = replaceLeaf(t, k - 1, (function (kk, d) { return function () { return split(d, 0.5, leaf(kk - 1), leaf(kk)); }; })(k, dir));
    }
    return t;
}

// The user's own KWin layout 25/50/25 (widths read from his tiles): 1st centre, 2nd right, 3rd left; more windows
// stack in the side columns (right, left, right…). Centre stays the big working window.
function columns(n, aspect, widths) {
    if (n <= 0) return null;
    var w = widths && widths.length === 3 ? widths : [0.25, 0.5, 0.25];
    if (n === 1) return leaf(0);
    function stack(ids) {
        if (ids.length === 1) return leaf(ids[0]);
        return split(2, 1 / ids.length, leaf(ids[0]), stack(ids.slice(1)));
    }
    var right = [1], left = [];
    for (var k = 2; k < n; k++) (k % 2 === 0 ? left : right).push(k);
    if (!left.length) return split(1, w[0] + w[1], leaf(0), stack(right));   // 2 windows: centre grows to the left edge
    return split(1, w[0], stack(left), split(1, w[1] / (w[1] + w[2]), leaf(0), stack(right)));
}

function build(name, n, aspect, widths) {
    name = canonical(name);
    if (name === "dwindle") return dwindle(n, aspect);
    if (name === "columns") return columns(n, aspect, widths);
    return gridSpiral(n, aspect);
}
