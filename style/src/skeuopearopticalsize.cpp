// SPDX-License-Identifier: GPL-2.0-or-later
#include "skeuopearopticalsize.h"

#include <QHash>
#include <QImage>
#include <QPixmap>
#include <cmath>
#include <deque>
#include <vector>

namespace Skeuopear::Optical
{
namespace
{
// T = median G-size of 35 common Breeze toolbar symbols (style/tools/toolbar_optical.py, 2026-12-15): the median keeps its size
constexpr qreal T = 0.62;
constexpr int Alpha = 96; // visible ink (R1L2 ALPHA_INK)
constexpr qreal Close = 0.06; // gaps the eye bridges, fraction of the box
constexpr qreal Cap = 0.90, Lo = 0.75, Hi = 1.40;

// pixels not reachable from the border through non-ink (4-connected) = ink + holes
std::vector<uint8_t> fillHoles(const std::vector<uint8_t> &m, int n)
{
    std::vector<uint8_t> out(m.size(), 0);
    std::deque<int> q;
    auto push = [&](int y, int x) {
        const int i = y * n + x;
        if (!m[i] && !out[i]) {
            out[i] = 1;
            q.push_back(i);
        }
    };
    for (int i = 0; i < n; ++i) {
        push(i, 0), push(i, n - 1), push(0, i), push(n - 1, i);
    }
    while (!q.empty()) {
        const int i = q.front();
        q.pop_front();
        const int y = i / n, x = i % n;
        if (y > 0)
            push(y - 1, x);
        if (y < n - 1)
            push(y + 1, x);
        if (x > 0)
            push(y, x - 1);
        if (x < n - 1)
            push(y, x + 1);
    }
    std::vector<uint8_t> r(m.size());
    for (size_t i = 0; i < m.size(); ++i)
        r[i] = !out[i];
    return r;
}

std::vector<uint8_t> morph(const std::vector<uint8_t> &m, int n, int r, bool grow)
{
    std::vector<uint8_t> out(m.size(), grow ? 0 : 1);
    for (int y = 0; y < n; ++y)
        for (int x = 0; x < n; ++x) {
            bool v = !grow;
            for (int dy = -r; dy <= r && v != grow; ++dy)
                for (int dx = -r; dx <= r; ++dx) {
                    if (dx * dx + dy * dy > r * r)
                        continue;
                    const int yy = y + dy, xx = x + dx;
                    const bool s = yy >= 0 && yy < n && xx >= 0 && xx < n && m[yy * n + xx];
                    if (s == grow) {
                        v = grow;
                        break;
                    }
                }
            out[y * n + x] = v;
        }
    return out;
}

Fit measure(const QIcon &icon, int box)
{
    const int n = 4 * box; // measure at 4x, as the study measured big
    const QImage img = icon.pixmap(QSize(n, n), 1.0).toImage().convertToFormat(QImage::Format_ARGB32).scaled(n, n);
    std::vector<uint8_t> ink(n * n);
    int x0 = n, y0 = n, x1 = -1, y1 = -1;
    for (int y = 0; y < n; ++y) {
        const QRgb *row = reinterpret_cast<const QRgb *>(img.constScanLine(y));
        for (int x = 0; x < n; ++x)
            if (qAlpha(row[x]) > Alpha) {
                ink[y * n + x] = 1;
                x0 = std::min(x0, x), x1 = std::max(x1, x), y0 = std::min(y0, y), y1 = std::max(y1, y);
            }
    }
    Fit f;
    if (x1 < 0)
        return f;
    const qreal w = qreal(x1 + 1 - x0) / n, h = qreal(y1 + 1 - y0) / n;
    const auto sil = fillHoles(ink, n);
    // solid: close gaps < 6 % on a padded canvas (never glued to the edge), fill holes
    const int r = std::max(1, int(std::lround(Close * n))), o = r + 1, m = n + 2 * o;
    std::vector<uint8_t> pad(m * m, 0);
    for (int y = 0; y < n; ++y)
        for (int x = 0; x < n; ++x)
            pad[(y + o) * m + x + o] = sil[y * n + x];
    const auto solidPad = fillHoles(morph(morph(pad, m, r, true), m, r, false), m);
    int solid = 0;
    for (int y = 0; y < n; ++y)
        for (int x = 0; x < n; ++x)
            solid += solidPad[(y + o) * m + x + o] || sil[y * n + x];
    const qreal size = std::sqrt(std::sqrt(w * h)) * std::sqrt(std::sqrt(qreal(solid) / (n * n)));
    const qreal longest = std::max(w, h);
    f.scale = std::clamp(std::min({T / std::max(size, 1e-3), Cap / longest, 1.0 / longest}), Lo, Hi);
    f.centre = QPointF((x0 + x1 + 1) / 2.0 / n, (y0 + y1 + 1) / 2.0 / n);
    return f;
}
}

Fit fit(const QIcon &icon, int box)
{
    static QHash<QPair<qint64, int>, Fit> cache;
    if (icon.isNull() || box <= 0 || qEnvironmentVariableIntValue("SKEUOPEAR_TOOLBAR_OPTICAL_OFF"))
        return {};
    const auto key = qMakePair(icon.cacheKey(), box);
    auto it = cache.constFind(key);
    if (it != cache.constEnd())
        return *it;
    const Fit f = measure(icon, box);
    cache.insert(key, f);
    return f;
}
}
