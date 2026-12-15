// SPDX-License-Identifier: GPL-3.0-or-later
#include "paint.h"

#include <QFileInfo>
#include <QHash>
#include <QJsonArray>
#include <QJsonDocument>
#include <QLinearGradient>
#include <QRadialGradient>
#include <QRandomGenerator>
#include <algorithm>
#include <cmath>

namespace Skeuopear
{

static QColor jcol(const QJsonValue &v, const QColor &d = QColor())
{
    if (!v.isString())
        return d;
    const QString s = v.toString();
    if (s.size() == 9) {
        QColor c(s.left(7));
        c.setAlpha(s.mid(7, 2).toInt(nullptr, 16));
        return c;
    }
    return QColor(s);
}

static QColor withAlpha(QColor c, qreal a)
{
    c.setAlphaF(c.alphaF() * a);
    return c;
}

// ---------- textures (tiles, generated once per parameter set) ----------

static QImage noiseTile(const QJsonObject &g)
{
    const int n = g.value(QStringLiteral("tile")).toInt(128);
    const int wmax = g.value(QStringLiteral("white_max")).toInt(9), bmax = g.value(QStringLiteral("black_max")).toInt(11);
    const qreal op = g.value(QStringLiteral("opacity")).toDouble(1.0);
    QRandomGenerator rng(g.value(QStringLiteral("seed")).toInt(7));
    QImage img(n, n, QImage::Format_ARGB32_Premultiplied);
    for (int y = 0; y < n; ++y) {
        auto *line = reinterpret_cast<QRgb *>(img.scanLine(y));
        for (int x = 0; x < n; ++x) {
            const int v = int(rng.bounded(wmax + bmax + 1)) - bmax;
            const int a = qRound(std::abs(v) * op);
            line[x] = v > 0 ? qRgba(a, a, a, a) : qRgba(0, 0, 0, a);
        }
    }
    return img;
}

// Value noise helper: smooth random field, period n.
static std::vector<float> valueNoise(int n, int cell, quint32 seed)
{
    const int g = std::max(1, n / cell);
    QRandomGenerator rng(seed);
    std::vector<float> grid(g * g);
    for (float &v : grid)
        v = float(rng.generateDouble());
    std::vector<float> out(n * n);
    for (int y = 0; y < n; ++y)
        for (int x = 0; x < n; ++x) {
            const float fx = float(x) / cell, fy = float(y) / cell;
            const int x0 = int(fx) % g, y0 = int(fy) % g, x1 = (x0 + 1) % g, y1 = (y0 + 1) % g;
            float tx = fx - std::floor(fx), ty = fy - std::floor(fy);
            tx = tx * tx * (3 - 2 * tx);
            ty = ty * ty * (3 - 2 * ty);
            const float a = grid[y0 * g + x0] * (1 - tx) + grid[y0 * g + x1] * tx;
            const float b = grid[y1 * g + x0] * (1 - tx) + grid[y1 * g + x1] * tx;
            out[y * n + x] = a * (1 - ty) + b * ty;
        }
    return out;
}

// Overlay tile for a material: white/black alpha over whatever base is below.
static QImage materialTile(const QJsonObject &m)
{
    const QString kind = m.value(QStringLiteral("kind")).toString();
    const int n = m.value(QStringLiteral("tile")).toInt(128);
    const qreal k = m.value(QStringLiteral("contrast")).toDouble(1.0);
    const quint32 seed = quint32(m.value(QStringLiteral("seed")).toInt(11));
    QImage img(n, n, QImage::Format_ARGB32_Premultiplied);
    img.fill(Qt::transparent);
    std::vector<float> v(n * n, 0.5f);
    QRandomGenerator rng(seed);
    if (kind == QLatin1String("linen")) {
        // woven threads: each row and column gets its own tone, threads alternate over/under
        std::vector<float> row(n), colv(n);
        for (int i = 0; i < n; ++i) {
            row[i] = float(rng.generateDouble());
            colv[i] = float(rng.generateDouble());
        }
        const int pitch = std::max(2, m.value(QStringLiteral("pitch")).toInt(2));
        for (int y = 0; y < n; ++y)
            for (int x = 0; x < n; ++x) {
                const bool over = ((x / pitch) + (y / pitch)) % 2 == 0;
                const float t = over ? row[y] : colv[x];
                const float edge = over ? ((y % pitch) == 0 ? -0.25f : 0.f) : ((x % pitch) == 0 ? -0.25f : 0.f);
                v[y * n + x] = 0.5f + (t - 0.5f) * 0.55f + edge + float(rng.generateDouble() - 0.5) * 0.25f;
            }
    } else if (kind == QLatin1String("brushed")) {
        std::vector<float> row(n);
        for (int y = 0; y < n; ++y)
            row[y] = float(rng.generateDouble());
        for (int y = 0; y < n; ++y) {
            float acc = float(rng.generateDouble());
            for (int x = 0; x < n; ++x) {
                acc = acc * 0.92f + float(rng.generateDouble()) * 0.08f;
                v[y * n + x] = 0.5f + (row[y] - 0.5f) * 0.6f + (acc - 0.5f) * 0.8f;
            }
        }
    } else if (kind == QLatin1String("leather")) {
        // pebbled grain: two octaves of value noise, embossed (light from the top)
        const int cell = m.value(QStringLiteral("cell")).toInt(4);
        auto a = valueNoise(n, cell, seed), b = valueNoise(n, cell * 4, seed + 1);
        std::vector<float> h(n * n);
        for (int i = 0; i < n * n; ++i)
            h[i] = a[i] * 0.7f + b[i] * 0.3f;
        for (int y = 0; y < n; ++y)
            for (int x = 0; x < n; ++x) {
                const float up = h[((y + n - 1) % n) * n + x];
                v[y * n + x] = 0.5f + (h[y * n + x] - up) * 2.2f + (h[y * n + x] - 0.5f) * 0.35f;
            }
    } else {
        return img;
    }
    const qreal wmax = m.value(QStringLiteral("white_max")).toDouble(26) * k, bmax = m.value(QStringLiteral("black_max")).toDouble(34) * k;
    for (int y = 0; y < n; ++y) {
        auto *line = reinterpret_cast<QRgb *>(img.scanLine(y));
        for (int x = 0; x < n; ++x) {
            const float d = std::clamp(v[y * n + x], 0.f, 1.f) - 0.5f;
            const int a = std::clamp(qRound(std::abs(d) * 2 * (d > 0 ? wmax : bmax)), 0, 255);
            line[x] = d > 0 ? qRgba(a, a, a, a) : qRgba(0, 0, 0, a);
        }
    }
    return img;
}

static const QImage &cachedTile(const QJsonObject &o, bool material)
{
    static QHash<QByteArray, QImage> cache;
    const QByteArray key = (material ? "m" : "g") + QJsonDocument(o).toJson(QJsonDocument::Compact);
    auto it = cache.find(key);
    if (it == cache.end())
        it = cache.insert(key, material ? materialTile(o) : noiseTile(o));
    return *it;
}

void fillPaint(QPainter *p, const QRectF &area, const QJsonValue &paint, const QString &recipeFile)
{
    if (paint.isString() || paint.isUndefined() || paint.isNull()) {
        p->fillRect(area, jcol(paint, QColor(0x3e, 0x3e, 0x3e)));
        return;
    }
    const QJsonObject o = paint.toObject();
    const QJsonArray g = o.value(QStringLiteral("gradient")).toArray();
    if (!g.isEmpty()) {
        const bool horiz = o.value(QStringLiteral("direction")).toString() == QLatin1String("horizontal");
        QLinearGradient lg(area.topLeft(), horiz ? area.topRight() : area.bottomLeft());
        const QJsonArray pos = o.value(QStringLiteral("positions")).toArray();
        for (int i = 0; i < g.size(); ++i)
            lg.setColorAt(pos.size() == g.size() ? pos[i].toDouble() : (g.size() == 1 ? 0 : qreal(i) / (g.size() - 1)), jcol(g[i]));
        p->fillRect(area, lg);
    } else if (o.contains(QStringLiteral("color"))) {
        p->fillRect(area, jcol(o.value(QStringLiteral("color"))));
    }
    const QString image = o.value(QStringLiteral("image")).toString();
    if (!image.isEmpty()) { // skins only (art never in the public repo)
        static QHash<QString, QImage> images;
        const QString path = QFileInfo(recipeFile).absolutePath() + QLatin1Char('/') + image;
        if (!images.contains(path))
            images.insert(path, QImage(path));
        p->drawTiledPixmap(area, QPixmap::fromImage(images.value(path)));
    }
    const QJsonObject mat = o.value(QStringLiteral("material")).toObject();
    if (!mat.isEmpty()) {
        const QImage &t = cachedTile(mat, true);
        p->save();
        p->setOpacity(p->opacity() * mat.value(QStringLiteral("opacity")).toDouble(1.0));
        p->setBrush(t);
        p->setPen(Qt::NoPen);
        p->setBrushOrigin(area.topLeft());
        p->drawRect(area);
        p->restore();
    }
    const QJsonObject grain = o.value(QStringLiteral("grain")).toObject();
    if (!grain.isEmpty()) {
        p->save();
        p->setBrush(cachedTile(grain, false));
        p->setPen(Qt::NoPen);
        p->setBrushOrigin(area.topLeft());
        p->drawRect(area);
        p->restore();
    }
}

// ---------- window buttons ----------

void drawBead(QPainter *p, const QRectF &box, const Recipe &r, const QString &kind, BeadState st, bool glyph)
{
    const bool grey = st == BeadState::Inactive || st == BeadState::Disabled;
    const std::array<QColor, 3> fallback{QColor(0xa5a7ab), QColor(0x6e7074), QColor(0x393b3e)};
    const auto c = r.beads.value(grey ? QStringLiteral("inactive") : kind, fallback);
    const qreal d = r.diameter, rad = d / 2;
    const QPointF ctr = box.center();
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(Qt::NoPen);
    if (st == BeadState::Disabled)
        p->setOpacity(0.55);
    if (r.buttonStyle == QLatin1String("flat")) { // plain dot: wild recipes
        p->setBrush(c[1]);
        p->drawEllipse(ctr, rad, rad);
    } else {
        p->setBrush(QColor(255, 255, 255, 26));
        p->drawEllipse(ctr + QPointF(0, 0.8), rad + 0.6, rad + 0.6); // etch below
        p->setBrush(QColor(0, 0, 0, 140));
        p->drawEllipse(ctr, rad + 0.6, rad + 0.6); // socket
        QRadialGradient g(ctr.x(), ctr.y() + rad * 0.55, rad * 1.25);
        g.setColorAt(0, c[0]);
        g.setColorAt(0.55, c[1]);
        g.setColorAt(1, c[2]);
        p->setBrush(g);
        p->drawEllipse(ctr, rad - 0.2, rad - 0.2);
        if (st == BeadState::Pressed) {
            p->setBrush(QColor(0, 0, 0, 71));
            p->drawEllipse(ctr, rad - 0.2, rad - 0.2);
        }
        const QRectF cap(ctr.x() - rad * 0.62, ctr.y() - rad * 0.9, rad * 1.24, rad * 0.78);
        QLinearGradient lg(0, cap.top(), 0, cap.bottom());
        lg.setColorAt(0, QColor(255, 255, 255, grey ? 115 : 217));
        lg.setColorAt(1, QColor(255, 255, 255, 10));
        p->setBrush(lg);
        p->drawEllipse(cap);
    }
    if (glyph && !grey) {
        QPen pen(withAlpha(r.glyph.value(kind, QColor(0, 0, 0, 160)), 0.85), std::max(1.1, d * 0.085));
        pen.setCapStyle(Qt::RoundCap);
        p->setPen(pen);
        const qreal k = d * 0.2;
        const qreal cx = ctr.x(), cy = ctr.y();
        if (kind == QLatin1String("close")) {
            p->drawLine(QPointF(cx - k, cy - k), QPointF(cx + k, cy + k));
            p->drawLine(QPointF(cx + k, cy - k), QPointF(cx - k, cy + k));
        } else if (kind == QLatin1String("minimize")) {
            p->drawLine(QPointF(cx - k - 0.6, cy), QPointF(cx + k + 0.6, cy));
        } else if (r.maximizeGlyph == QLatin1String("arrows")) { // full-screen arrows
            p->drawLine(QPointF(cx - k, cy + k), QPointF(cx + k, cy - k));
            p->drawLine(QPointF(cx + k, cy - k), QPointF(cx + k * 0.1, cy - k));
            p->drawLine(QPointF(cx + k, cy - k), QPointF(cx + k, cy - k * 0.1));
        } else {
            p->drawLine(QPointF(cx - k - 0.3, cy), QPointF(cx + k + 0.3, cy));
            p->drawLine(QPointF(cx, cy - k - 0.3), QPointF(cx, cy + k + 0.3));
        }
    }
    p->restore();
}

// ---------- ornaments ----------

static QList<int> cornerList(const QJsonObject &o, const QStringList &dflt)
{
    static const QStringList names{QStringLiteral("top_left"), QStringLiteral("top_right"), QStringLiteral("bottom_right"),
                                   QStringLiteral("bottom_left")};
    QStringList want = dflt;
    if (o.value(QStringLiteral("corners")).isArray()) {
        want.clear();
        for (const QJsonValue &v : o.value(QStringLiteral("corners")).toArray())
            want << v.toString();
    }
    QList<int> out;
    for (const QString &s : want)
        if (names.contains(s))
            out << int(names.indexOf(s));
    return out;
}

// local corner frame: origin at the window corner, +x/+y point into the window
static QTransform cornerXf(const QRectF &win, int i)
{
    switch (i) {
    case 0:
        return QTransform(1, 0, 0, 1, win.left(), win.top());
    case 1:
        return QTransform(-1, 0, 0, 1, win.right(), win.top());
    case 2:
        return QTransform(-1, 0, 0, -1, win.right(), win.bottom());
    default:
        return QTransform(1, 0, 0, -1, win.left(), win.bottom());
    }
}

static void metalFill(QPainter *p, const QPainterPath &path, const QJsonArray &metal)
{
    const QRectF b = path.boundingRect();
    QLinearGradient lg(b.topLeft(), b.bottomRight());
    lg.setColorAt(0, jcol(metal.at(0), QColor(0xf3d58a)));
    lg.setColorAt(0.45, jcol(metal.at(1), QColor(0xb8862b)));
    lg.setColorAt(1, jcol(metal.at(2), QColor(0x5e3d0e)));
    p->setBrush(lg);
    p->setPen(QPen(QColor(0, 0, 0, 150), 0.8));
    p->drawPath(path);
}

static void cornerGuard(QPainter *p, const QRectF &win, const Ornament &o, OrnamentLayer layer)
{
    const qreal s = o.p.value(QStringLiteral("size")).toDouble(20), ov = o.p.value(QStringLiteral("overhang")).toDouble(3);
    const qreal R = o.p.value(QStringLiteral("radius")).toDouble(3);
    const QJsonArray metal = o.p.value(QStringLiteral("metal")).toArray();
    for (int i : cornerList(o.p, {QStringLiteral("top_left"), QStringLiteral("top_right")})) {
        const bool bottom = i >= 2;
        if (bottom && layer == OrnamentLayer::Bar)
            continue; // the frame cannot draw over the window's content; the shadow carries the outside rim
        QPainterPath local;
        if (bottom) { // L-shaped rim hugging the corner from outside (content covers the inside)
            local.moveTo(-ov + R, -ov);
            local.lineTo(s, -ov);
            local.lineTo(s, 0.5);
            local.lineTo(0.5, 0.5);
            local.lineTo(0.5, s);
            local.lineTo(-ov, s);
            local.lineTo(-ov, -ov + R);
            local.quadTo(-ov, -ov, -ov + R, -ov);
        } else { // book-corner cap
            local.moveTo(-ov + R, -ov);
            local.lineTo(s, -ov);
            local.lineTo(-ov, s);
            local.lineTo(-ov, -ov + R);
            local.quadTo(-ov, -ov, -ov + R, -ov);
        }
        const QTransform xf = cornerXf(win, i);
        const QPainterPath path = xf.map(local);
        p->save();
        p->setRenderHint(QPainter::Antialiasing);
        if (layer == OrnamentLayer::Shadow) { // its own small cast shadow
            p->setPen(Qt::NoPen);
            p->setBrush(QColor(0, 0, 0, 70));
            p->drawPath(path.translated(0, 1.2));
        }
        metalFill(p, path, metal);
        p->setPen(QPen(QColor(255, 255, 255, 90), 0.8));
        p->setBrush(Qt::NoBrush);
        p->drawLine(xf.map(QLineF(-ov + R, -ov + 0.8, s - 2, -ov + 0.8)));
        if (!bottom && o.p.value(QStringLiteral("rivet")).toBool(true)) {
            const QPointF c = xf.map(QPointF(s * 0.22, s * 0.22));
            QRadialGradient rg(c - QPointF(0.6, 0.6), 2.2);
            rg.setColorAt(0, QColor(255, 250, 230));
            rg.setColorAt(1, jcol(metal.at(2), QColor(0x5e3d0e)));
            p->setBrush(rg);
            p->setPen(QPen(QColor(0, 0, 0, 120), 0.5));
            p->drawEllipse(c, 1.6, 1.6);
        }
        p->restore();
    }
}

static void ribbon(QPainter *p, const QRectF &win, const Ornament &o)
{
    const qreal inset = o.p.value(QStringLiteral("inset")).toDouble(26), w = o.p.value(QStringLiteral("width")).toDouble(11);
    const qreal len = o.p.value(QStringLiteral("length")).toDouble(30), notch = o.p.value(QStringLiteral("notch")).toDouble(5);
    const QJsonArray c = o.p.value(QStringLiteral("color")).toArray();
    const bool right = o.p.value(QStringLiteral("at")).toString(QStringLiteral("bottom_right")) == QLatin1String("bottom_right");
    const qreal x0 = right ? win.right() - inset - w : win.left() + inset, y0 = win.bottom() - 6;
    QPainterPath path;
    path.moveTo(x0, y0);
    path.lineTo(x0 + w, y0);
    path.lineTo(x0 + w, win.bottom() + len);
    path.lineTo(x0 + w / 2, win.bottom() + len - notch);
    path.lineTo(x0, win.bottom() + len);
    path.closeSubpath();
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(Qt::NoPen);
    p->setBrush(QColor(0, 0, 0, 60));
    p->drawPath(path.translated(1, 1.5));
    QLinearGradient lg(x0, 0, x0 + w, 0); // satin: light band down the middle
    lg.setColorAt(0, jcol(c.at(2), QColor(0x5a0f14)));
    lg.setColorAt(0.45, jcol(c.at(0), QColor(0xd4444c)));
    lg.setColorAt(1, jcol(c.at(1), QColor(0x8e1c24)));
    p->setBrush(lg);
    p->drawPath(path);
    QLinearGradient shade(0, win.bottom(), 0, win.bottom() + 6); // comes out from under the window
    shade.setColorAt(0, QColor(0, 0, 0, 120));
    shade.setColorAt(1, QColor(0, 0, 0, 0));
    p->setBrush(shade);
    p->drawRect(QRectF(x0, win.bottom(), w, 6));
    p->restore();
}

static void stitch(QPainter *p, const Recipe &r, const QRectF &win, const Ornament &o)
{
    const qreal in = o.p.value(QStringLiteral("inset")).toDouble(3);
    QPen pen(jcol(o.p.value(QStringLiteral("color")), QColor(240, 220, 180, 120)), o.p.value(QStringLiteral("width")).toDouble(1));
    pen.setDashPattern({3, 2});
    pen.setCapStyle(Qt::FlatCap);
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    const QRectF bar(win.left(), win.top(), win.width(), r.titlebar);
    p->setClipRect(bar.adjusted(0, 0, 0, -in), Qt::IntersectClip);
    auto cs = r.corners;
    for (auto &c : cs)
        c.r = std::max<qreal>(0, c.r - in);
    p->setPen(pen);
    p->setBrush(Qt::NoBrush);
    p->drawPath(framePath(win.adjusted(in, in, -in, -in), cs));
    p->setClipping(false);
    p->drawLine(QPointF(win.left() + in, bar.bottom() - in), QPointF(win.right() - in, bar.bottom() - in));
    p->restore();
}

void drawOrnaments(QPainter *p, const Recipe &r, bool active, const QRectF &win, OrnamentLayer layer)
{
    Q_UNUSED(active)
    for (const Ornament &o : r.ornaments) {
        if (o.kind == QLatin1String("corner_guard"))
            cornerGuard(p, win, o, layer);
        else if (o.kind == QLatin1String("ribbon") && layer == OrnamentLayer::Shadow)
            ribbon(p, win, o);
        else if (o.kind == QLatin1String("stitch") && layer == OrnamentLayer::Bar)
            stitch(p, r, win, o);
    }
}

qreal ornamentReach(const Recipe &r)
{
    qreal m = 0;
    for (const Ornament &o : r.ornaments) {
        if (o.kind == QLatin1String("corner_guard"))
            m = std::max(m, o.p.value(QStringLiteral("overhang")).toDouble(3) + 2);
        else if (o.kind == QLatin1String("ribbon"))
            m = std::max(m, o.p.value(QStringLiteral("length")).toDouble(30) + 3);
    }
    return m;
}

qreal ornamentInward(const Recipe &r)
{
    qreal m = 0;
    for (const Ornament &o : r.ornaments) {
        if (o.kind == QLatin1String("corner_guard"))
            m = std::max(m, o.p.value(QStringLiteral("size")).toDouble(20) + 2);
        else if (o.kind == QLatin1String("ribbon"))
            m = std::max(m, o.p.value(QStringLiteral("inset")).toDouble(26) + o.p.value(QStringLiteral("width")).toDouble(11) + 3);
    }
    return m;
}

// ---------- shadow ----------

// Three box blurs ~ gaussian with standard deviation sigma, on an Alpha8 image, in place.
static void blurAlpha(QImage &img, qreal sigma)
{
    if (sigma <= 0.3)
        return;
    const int w = img.width(), h = img.height();
    const qreal wIdeal = std::sqrt(12 * sigma * sigma / 3 + 1);
    int wl = int(std::floor(wIdeal));
    if (wl % 2 == 0)
        --wl;
    const int wu = wl + 2;
    const qreal mIdeal = (12 * sigma * sigma - 3 * wl * wl - 4 * 3 * wl - 3 * 3) / (-4 * wl - 4);
    const int mm = qRound(mIdeal);
    std::vector<float> a(w * h), b(w * h);
    for (int y = 0; y < h; ++y)
        for (int x = 0; x < w; ++x)
            a[y * w + x] = img.constScanLine(y)[x];
    for (int pass = 0; pass < 3; ++pass) {
        const int r = ((pass < mm ? wl : wu) - 1) / 2;
        const float inv = 1.0f / (2 * r + 1);
        for (int y = 0; y < h; ++y) { // horizontal
            float acc = 0;
            for (int x = -r; x <= r; ++x)
                acc += a[y * w + std::clamp(x, 0, w - 1)];
            for (int x = 0; x < w; ++x) {
                b[y * w + x] = acc * inv;
                acc += a[y * w + std::min(x + r + 1, w - 1)] - a[y * w + std::max(x - r, 0)];
            }
        }
        for (int x = 0; x < w; ++x) { // vertical
            float acc = 0;
            for (int y = -r; y <= r; ++y)
                acc += b[std::clamp(y, 0, h - 1) * w + x];
            for (int y = 0; y < h; ++y) {
                a[y * w + x] = acc * inv;
                acc += b[std::min(y + r + 1, h - 1) * w + x] - b[std::max(y - r, 0) * w + x];
            }
        }
    }
    for (int y = 0; y < h; ++y)
        for (int x = 0; x < w; ++x)
            img.scanLine(y)[x] = uchar(std::clamp(qRound(a[y * w + x]), 0, 255));
}

static QColor crtTone(const QColor &c, const Crt &k, bool active)
{
    if (active)
        return c;
    float h, s, l, a;
    c.getHslF(&h, &s, &l, &a);
    return QColor::fromHslF(h, s * (1 - k.inactiveDesaturate), l * (1 - k.inactiveDarken), a);
}

static QLinearGradient crtGradient(const QList<QPair<qreal, QColor>> &stops, qreal y0, qreal y1, const Crt &k, bool active)
{
    QLinearGradient g(0, y0, 0, y1);
    for (const auto &s : stops)
        g.setColorAt(std::clamp<qreal>(s.first, 0, 1), crtTone(s.second, k, active));
    return g;
}

void drawCrtCase(QPainter *p, const Recipe &r, bool active, const QRectF &win, const std::array<Corner, 4> &c, const QRectF &client)
{
    const Crt &k = r.crt;
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    // case body + its dark edge, then a light line just inside (the moulded rim)
    const qreal ew = k.edgeWidth;
    auto inset = [&c](qreal d) {
        auto cs = c;
        for (auto &x : cs)
            x.r = std::max<qreal>(0, x.r - d);
        return cs;
    };
    p->setPen(Qt::NoPen);
    p->setBrush(crtGradient(k.caseStops, win.top(), win.bottom(), k, active));
    p->drawPath(framePath(win, c));
    if (ew > 0) {
        p->setBrush(Qt::NoBrush);
        p->setPen(QPen(crtTone(k.edge, k, active), ew));
        p->drawPath(framePath(win.adjusted(ew / 2, ew / 2, -ew / 2, -ew / 2), inset(ew / 2)));
        p->setPen(QPen(k.shine, 1));
        p->drawPath(framePath(win.adjusted(ew + 0.5, ew + 0.5, -ew - 0.5, -ew - 0.5), inset(ew + 0.5)));
    }
    // sunk bezel: a ring round the client, dark at the top (shadowed) to light at the bottom (lit lip)
    if (r.bezel > 0 && !client.isEmpty()) {
        const QRectF b = client.adjusted(-r.bezel, -r.bezel, r.bezel, r.bezel);
        p->setPen(QPen(crtTone(k.bezelEdge, k, active), 1));
        p->setBrush(crtGradient(k.bezelStops, b.top(), b.bottom(), k, active));
        p->drawRoundedRect(b.adjusted(0.5, 0.5, -0.5, -0.5), k.bezelRadius, k.bezelRadius);
        p->setBrush(Qt::NoBrush);
        p->setPen(QPen(crtTone(k.screenEdge, k, active), 1.2));
        p->drawRect(client.adjusted(-0.6, -0.6, 0.6, 0.6));
    }
    // chin: vents on the left, power LED on the right (off when the window is inactive)
    const qreal chinTop = client.isEmpty() ? win.bottom() : client.bottom() + r.bezel;
    const qreal cy = (chinTop + win.bottom()) / 2;
    if (win.bottom() - chinTop >= k.ventH + 4) {
        const qreal side = r.border.left();
        p->setPen(Qt::NoPen);
        for (int i = 0; i < k.vents; ++i) {
            const qreal x = win.left() + side + k.ventX + i * k.ventGap, y = std::round(cy - k.ventH / 2);
            p->setBrush(crtTone(k.vent, k, active));
            p->drawRoundedRect(QRectF(x, y, k.ventW, k.ventH), k.ventW / 2, k.ventW / 2);
            p->setBrush(k.ventShine);
            p->drawRoundedRect(QRectF(x + 0.5, y + k.ventH, k.ventW - 0.5, 1), 0.5, 0.5);
        }
        const QPointF led(win.right() - r.border.right() - k.ledX, cy);
        if (active) {
            QRadialGradient halo(led, k.ledR * 3);
            QColor h0 = k.led, h1 = k.led;
            h0.setAlpha(70);
            h1.setAlpha(0);
            halo.setColorAt(0, h0);
            halo.setColorAt(1, h1);
            p->setBrush(halo);
            p->drawEllipse(led, k.ledR * 3, k.ledR * 3);
            QRadialGradient g(led - QPointF(1, 1), k.ledR);
            g.setColorAt(0, k.ledHi);
            g.setColorAt(0.45, k.led);
            g.setColorAt(1, k.ledLo);
            p->setBrush(g);
        } else {
            QRadialGradient g(led - QPointF(1, 1), k.ledR);
            g.setColorAt(0, k.ledOff.lighter(125));
            g.setColorAt(1, k.ledOff.darker(140));
            p->setBrush(g);
        }
        p->setPen(QPen(QColor(0, 0, 0, 90), 0.8));
        p->drawEllipse(led, k.ledR, k.ledR);
    }
    p->restore();
}

std::shared_ptr<KDecoration3::DecorationShadow> shadowFor(const std::shared_ptr<const Recipe> &r, bool active)
{
    // keyed by the recipe's address, so each entry keeps its recipe alive: a freed recipe's address reused by a new one
    // (every corner-radius change makes a new recipe) would otherwise get the old shadow, old corners and all (R2F).
    // Entries whose recipe nobody else holds any more are dropped.
    struct Entry {
        std::shared_ptr<const Recipe> recipe;
        std::shared_ptr<KDecoration3::DecorationShadow> shadow;
    };
    static QHash<QPair<const Recipe *, bool>, Entry> cache;
    const auto key = qMakePair(r.get(), active);
    if (auto it = cache.constFind(key); it != cache.constEnd())
        return it->shadow;
    for (auto it = cache.begin(); it != cache.end();) {
        // held by: this entry (+ its other-state twin) only = no frame or recipe cache uses it any more
        const long others = cache.contains(qMakePair(it.key().first, !it.key().second)) ? 2 : 1;
        if (it->recipe.use_count() <= others && it->recipe != r)
            it = cache.erase(it);
        else
            ++it;
    }
    const StateSpec &st = r->state(active);
    qreal pad = ornamentReach(*r);
    for (const ShadowLayer &l : st.shadow)
        pad = std::max(pad, std::ceil(l.blur * 3 + std::max(std::abs(l.dx), std::abs(l.dy)) + l.spread));
    pad = std::max<qreal>(pad, 1);
    qreal inward = ornamentInward(*r);
    for (const Corner &c : r->corners)
        inward = std::max(inward, c.r + 2);
    for (const ShadowLayer &l : st.shadow)
        inward = std::max(inward, std::ceil(l.blur * 3 + std::max(std::abs(l.dx), std::abs(l.dy))));
    const int P = int(std::ceil(pad)), C = int(std::ceil(inward));
    const int side = 2 * (P + C) + 1;
    const QRectF win(P, P, side - 2 * P, side - 2 * P);
    const QPainterPath shape = framePath(win, r->corners);

    QImage img(side, side, QImage::Format_ARGB32_Premultiplied);
    img.fill(Qt::transparent);
    QPainter p(&img);
    for (const ShadowLayer &l : st.shadow) {
        QImage a(side, side, QImage::Format_Alpha8);
        a.fill(0);
        {
            QPainter ap(&a);
            ap.setRenderHint(QPainter::Antialiasing);
            ap.setPen(Qt::NoPen);
            ap.setBrush(QColor(0, 0, 0, qRound(255 * l.alpha)));
            ap.drawPath(framePath(win.adjusted(-l.spread, -l.spread, l.spread, l.spread).translated(l.dx, l.dy), r->corners));
        }
        blurAlpha(a, l.blur);
        QImage layer(side, side, QImage::Format_ARGB32_Premultiplied);
        layer.fill(l.color);
        {
            QPainter lp(&layer);
            lp.setCompositionMode(QPainter::CompositionMode_DestinationIn);
            lp.drawImage(0, 0, a);
        }
        p.drawImage(0, 0, layer);
    }
    // nothing under the window itself (translucent bars must not show the shadow through)
    p.setRenderHint(QPainter::Antialiasing);
    p.setCompositionMode(QPainter::CompositionMode_DestinationOut);
    p.setPen(Qt::NoPen);
    p.setBrush(Qt::black);
    p.drawPath(shape);
    p.setCompositionMode(QPainter::CompositionMode_SourceOver);
    drawOrnaments(&p, *r, active, win, OrnamentLayer::Shadow);
    p.end();

    auto sh = std::make_shared<KDecoration3::DecorationShadow>();
    sh->setPadding(QMarginsF(P, P, P, P));
    sh->setInnerShadowRect(QRectF(P + C, P + C, 1, 1));
    sh->setShadow(img);
    if (qEnvironmentVariableIsSet("SKEUOPEAR_FRAME_DUMP"))
        img.save(qEnvironmentVariable("SKEUOPEAR_FRAME_DUMP") + QStringLiteral("/shadow-%1-%2.png").arg(r->id, active ? QStringLiteral("active") : QStringLiteral("inactive")));
    cache.insert(key, Entry{r, sh});
    return sh;
}

} // namespace Skeuopear
