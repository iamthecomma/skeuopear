// SPDX-License-Identifier: GPL-3.0-or-later
#include "iconsize.h"

#include <QPainter>
#include <QtMath>
#include <algorithm>
#include <vector>

namespace IconSize {

namespace {
constexpr int kAlphaInk = 96;      // measure.py ALPHA_INK
constexpr double kClose = 0.06;    // measure.py CLOSE: gaps the eye bridges, fraction of the box
constexpr double kCap = 0.90;      // rules.py CAPS["G"]
constexpr double kClampLo = 0.75, kClampHi = 1.40;
// T: the median icon keeps today's size (R1L2 port note). A typical theme app icon (bbox 0.84 x 0.84, solid 0.66,
// the median of the D3 measurements) has size sqrt(0.84 * sqrt(0.66)) = 0.826 -> scale 1 at T = 0.83.
constexpr double kTarget = 0.83;

using Mask = std::vector<uint8_t>;

// flood the background from the border; whatever it cannot reach is inside the shape (holes filled)
Mask fillHoles(const Mask &m, int n)
{
    Mask outside(m.size(), 0);
    std::vector<int> stack;
    auto push = [&](int x, int y) {
        const int i = y * n + x;
        if (!m[i] && !outside[i]) { outside[i] = 1; stack.push_back(i); }
    };
    for (int i = 0; i < n; ++i) { push(i, 0); push(i, n - 1); push(0, i); push(n - 1, i); }
    while (!stack.empty()) {
        const int i = stack.back(); stack.pop_back();
        const int x = i % n, y = i / n;
        if (x > 0) push(x - 1, y);
        if (x < n - 1) push(x + 1, y);
        if (y > 0) push(x, y - 1);
        if (y < n - 1) push(x, y + 1);
    }
    Mask r(m.size());
    for (size_t i = 0; i < m.size(); ++i) r[i] = !outside[i];
    return r;
}

// binary dilate (grow=true) or erode with a disk of radius r; outside the canvas counts as empty
Mask morph(const Mask &m, int n, int r, bool grow)
{
    std::vector<std::pair<int, int>> disk;
    for (int dy = -r; dy <= r; ++dy)
        for (int dx = -r; dx <= r; ++dx)
            if (dx * dx + dy * dy <= r * r) disk.emplace_back(dx, dy);
    Mask out(m.size(), 0);
    for (int y = 0; y < n; ++y)
        for (int x = 0; x < n; ++x) {
            bool hit = !grow;
            for (auto [dx, dy] : disk) {
                const int xx = x + dx, yy = y + dy;
                const bool v = xx >= 0 && yy >= 0 && xx < n && yy < n && m[yy * n + xx];
                if (grow && v) { hit = true; break; }
                if (!grow && !v) { hit = false; break; }
            }
            out[y * n + x] = hit;
        }
    return out;
}
}

double target()
{
    bool ok = false;
    const double t = qEnvironmentVariable("SKEUOPEAR_ICON_T").toDouble(&ok);
    return ok && t > 0.2 && t < 2 ? t : kTarget;
}

Footprint measure(const QImage &in)
{
    Footprint f;
    if (in.isNull()) return f;
    // measured at 128 px whatever the request: the rule must not change with the Dock's size
    const int n = 128;
    QImage img = in.convertToFormat(QImage::Format_ARGB32_Premultiplied);
    if (img.width() != n || img.height() != n)
        img = img.scaled(n, n, Qt::IgnoreAspectRatio, Qt::SmoothTransformation);
    Mask ink(n * n, 0);
    int x0 = n, x1 = -1, y0 = n, y1 = -1;
    for (int y = 0; y < n; ++y) {
        const QRgb *line = reinterpret_cast<const QRgb *>(img.constScanLine(y));
        for (int x = 0; x < n; ++x)
            if (qAlpha(line[x]) > kAlphaInk) {
                ink[y * n + x] = 1;
                x0 = std::min(x0, x); x1 = std::max(x1, x); y0 = std::min(y0, y); y1 = std::max(y1, y);
            }
    }
    if (x1 < 0) return f;
    f.empty = false;
    f.w = (x1 + 1 - x0) / double(n);
    f.h = (y1 + 1 - y0) / double(n);
    f.cx = (x0 + x1 + 1) / 2.0 / n;
    f.cy = (y0 + y1 + 1) / 2.0 / n;
    const Mask sil = fillHoles(ink, n);
    // closing on a padded canvas (padding so the closing never glues the shape to the edge), then holes filled
    const int r = std::max(1, int(std::lround(kClose * n)));
    const int pn = n + 2 * (r + 1);
    Mask padded(pn * pn, 0);
    for (int y = 0; y < n; ++y)
        for (int x = 0; x < n; ++x) padded[(y + r + 1) * pn + x + r + 1] = sil[y * n + x];
    const Mask closed = fillHoles(morph(morph(padded, pn, r, true), pn, r, false), pn);
    long count = 0;
    for (int y = 0; y < n; ++y)
        for (int x = 0; x < n; ++x)
            count += closed[(y + r + 1) * pn + x + r + 1] || sil[y * n + x];
    f.solid = count / double(n * n);
    return f;
}

double scaleFor(const Footprint &f)
{
    if (f.empty) return 1.0;
    const double bb = std::sqrt(std::max(f.w * f.h, 1e-4));
    const double size = std::sqrt(bb * std::sqrt(std::max(f.solid, 1e-4)));
    const double longest = std::max({f.w, f.h, 1e-3});
    double s = target() / size;
    s = std::min(s, kCap / longest);
    s = std::min(s, 1.0 / longest);
    return std::clamp(s, kClampLo, kClampHi);
}

QImage normalise(const QImage &img, Footprint *out, double *scaleOut)
{
    const Footprint f = measure(img);
    if (out) *out = f;
    const double s = scaleFor(f);
    if (scaleOut) *scaleOut = s;
    if (f.empty) return img;
    // paint in pixels (DPR 1 on both), then hand back the source's DPR: a DPR-2 canvas made QPainter's logical
    // coordinates half of the pixel maths below
    QImage src = img;
    src.setDevicePixelRatio(1.0);
    QImage dst(img.size(), QImage::Format_ARGB32_Premultiplied);
    dst.fill(Qt::transparent);
    QPainter p(&dst);
    p.setRenderHint(QPainter::SmoothPixmapTransform);
    const double W = img.width(), H = img.height();
    // the visible box's centre lands on the box's centre; whole pixels so edges stay sharp
    const double dw = W * s, dh = H * s;
    const double dx = std::round(W / 2 - f.cx * dw), dy = std::round(H / 2 - f.cy * dh);
    p.drawImage(QRectF(dx, dy, std::round(dw), std::round(dh)), src);
    p.end();
    dst.setDevicePixelRatio(img.devicePixelRatio());
    return dst;
}

}
