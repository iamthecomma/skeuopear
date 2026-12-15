#include "chipprovider.h"

#include <QCoreApplication>
#include <QFile>
#include <QIcon>
#include <QMutexLocker>
#include <QPainter>
#include <QPainterPath>
#include <QRadialGradient>
#include <QThread>
#include <QUrl>
#include <QtMath>

#include <algorithm>
#include <cmath>

namespace {

// the light: one lamp above the table's upper left, for every chip alike (shadows fall to the lower right)
const QPointF Light(-0.62, -0.78);

// the icon theme lives in the GUI thread: fetch the icon's pixels there (the chip itself is drawn in the loader thread)
QImage iconImage(const QString &name, int px)
{
    QImage out;
    auto fetch = [&] {
        QIcon icon;
        if (name.startsWith(QLatin1Char('/')) && QFile::exists(name)) {
            icon = QIcon(name);
        } else {
            icon = QIcon::fromTheme(name);
            if (icon.isNull()) icon = QIcon::fromTheme(QStringLiteral("application-x-executable"));
        }
        QImage img = icon.pixmap(QSize(px, px), 1.0).toImage();
        if (!img.isNull() && img.size() != QSize(px, px)) {
            // an icon smaller than asked (a fixed-size bitmap): scaled up, centred in the square
            QImage sq(px, px, QImage::Format_ARGB32_Premultiplied);
            sq.fill(Qt::transparent);
            const QImage s = img.scaled(px, px, Qt::KeepAspectRatio, Qt::SmoothTransformation);
            QPainter(&sq).drawImage((px - s.width()) / 2, (px - s.height()) / 2, s);
            img = sq;
        }
        out = img.convertToFormat(QImage::Format_ARGB32_Premultiplied);
    };
    if (QThread::currentThread() == QCoreApplication::instance()->thread()) {
        fetch();
    } else {
        QMetaObject::invokeMethod(QCoreApplication::instance(), fetch, Qt::BlockingQueuedConnection);
    }
    return out;
}

// a Gaussian-like blur of an ARGB32_Premultiplied picture: three box blurs each way, done once per chip
void boxBlur(QImage &img, int radius)
{
    if (radius < 1) return;
    const int w = img.width(), h = img.height();
    QList<quint32> line(std::max(w, h));
    auto pass = [&](bool horizontal) {
        const int n = horizontal ? w : h, lines = horizontal ? h : w;
        for (int l = 0; l < lines; ++l) {
            auto at = [&](int i) -> quint32 & {
                return horizontal ? reinterpret_cast<quint32 *>(img.scanLine(l))[i]
                                  : reinterpret_cast<quint32 *>(img.scanLine(i))[l];
            };
            for (int i = 0; i < n; ++i) line[i] = at(i);
            int sum[4] = {0, 0, 0, 0};
            auto add = [&](quint32 p, int sign) {
                sum[0] += sign * int(p & 0xff);
                sum[1] += sign * int((p >> 8) & 0xff);
                sum[2] += sign * int((p >> 16) & 0xff);
                sum[3] += sign * int(p >> 24);
            };
            const int span = 2 * radius + 1;
            for (int i = -radius; i <= radius; ++i) {
                if (i >= 0 && i < n) add(line[i], 1);
            }
            for (int i = 0; i < n; ++i) {
                at(i) = quint32(sum[0] / span) | quint32(sum[1] / span) << 8 | quint32(sum[2] / span) << 16 |
                        quint32(sum[3] / span) << 24;
                const int out = i - radius, in = i + radius + 1;
                if (out >= 0) add(line[out], -1);
                if (in < n) add(line[in], 1);
            }
        }
    };
    for (int k = 0; k < 3; ++k) {
        pass(true);
        pass(false);
    }
}

// the picture's alpha as a black silhouette of the given opacity
QImage silhouette(const QImage &src, qreal opacity)
{
    QImage s(src.size(), QImage::Format_ARGB32_Premultiplied);
    s.fill(Qt::transparent);
    QPainter p(&s);
    p.drawImage(0, 0, src);
    p.setCompositionMode(QPainter::CompositionMode_SourceIn);
    p.fillRect(s.rect(), QColor(0, 0, 0, qRound(255 * opacity)));
    return s;
}

QColor shade(const QColor &c, qreal dl, qreal ds = 0)
{
    float h, s, l, a;
    c.getHslF(&h, &s, &l, &a);
    return QColor::fromHslF(h < 0 ? 0 : h, std::clamp<float>(s + ds, 0, 1), std::clamp<float>(l + dl, 0, 1), a);
}

qreal luminance(QRgb p)
{
    return (0.2126 * qRed(p) + 0.7152 * qGreen(p) + 0.0722 * qBlue(p)) / 255.0;
}

} // namespace

ChipProvider::ChipProvider()
    : QQuickImageProvider(QQuickImageProvider::Image, QQmlImageProviderBase::ForceAsynchronousImageLoading)
{
}

ChipProvider::Analysis ChipProvider::analyse(const QImage &iconIn)
{
    const QImage icon = iconIn.convertToFormat(QImage::Format_ARGB32);
    const int n = icon.width();
    const qreal c = (n - 1) / 2.0;
    Analysis a;
    if (n == 0) return a;

    // where the icon has paint: its reach from the centre (what must fit inside the round face) and its extent
    int x0 = n, y0 = n, x1 = -1, y1 = -1;
    qreal reach = 0;
    for (int y = 0; y < n; ++y) {
        const QRgb *row = reinterpret_cast<const QRgb *>(icon.constScanLine(y));
        for (int x = 0; x < n; ++x) {
            if (qAlpha(row[x]) < 40) continue;
            x0 = std::min(x0, x), x1 = std::max(x1, x), y0 = std::min(y0, y), y1 = std::max(y1, y);
            reach = std::max(reach, std::hypot(x - c, y - c) + 0.5);
        }
    }
    if (x1 < 0) return a;
    a.reach = reach / n;
    a.extent = std::max(x1 - x0 + 1, y1 - y0 + 1) / qreal(n);

    // its palette: hue buckets weighted by how colourful each solid pixel is; and how light its outer edge is (the
    // chip touches the edge: the chip's lightness keeps away from it, so the icon never melts into its chip)
    constexpr int Bins = 24;
    qreal weight[Bins] = {}, satSum[Bins] = {}, total = 0, edgeSum = 0, edgeN = 0;
    for (int y = 0; y < n; ++y) {
        const QRgb *row = reinterpret_cast<const QRgb *>(icon.constScanLine(y));
        for (int x = 0; x < n; ++x) {
            const QRgb p = row[x];
            if (qAlpha(p) < 200) continue;
            total += 1;
            if (std::hypot(x - c, y - c) > reach * 0.82) {
                edgeSum += luminance(p);
                edgeN += 1;
            }
            const QColor col = QColor::fromRgb(p);
            float h, s, l, al;
            col.getHslF(&h, &s, &l, &al);
            if (h < 0 || s < 0.22f || l < 0.12f || l > 0.92f) continue;
            const qreal w = s * (1 - std::abs(2 * l - 1));
            const int b = std::min(Bins - 1, int(h * Bins));
            weight[b] += w;
            satSum[b] += w * s;
        }
    }
    const qreal edge = edgeN > 0 ? edgeSum / edgeN : 0.5;
    qreal best = 0;
    int bestBin = -1;
    qreal colourful = 0;
    for (int b = 0; b < Bins; ++b) {
        colourful += weight[b];
        const qreal smooth = weight[b] * 2 + weight[(b + 1) % Bins] + weight[(b + Bins - 1) % Bins];
        if (smooth > best) best = smooth, bestBin = b;
    }

    // the chip's tone: a deep, rich one unless the icon's edge is dark too; judged by luminance (a red and a yellow of
    // the same HSL lightness are not equally light), so the icon never melts into its chip
    auto pick = [&](qreal hue, qreal sat, std::initializer_list<qreal> tones) {
        QColor chosen;
        qreal chosenGap = -1;
        for (qreal t : tones) {
            // a light chip is a clay one: calm, never candy-coloured
            const QColor col = QColor::fromHslF(hue, t > 0.5 ? sat * 0.5 : sat, t);
            const qreal gap = std::abs(luminance(col.rgb()) - edge);
            if (gap >= 0.24) return col;
            if (gap > chosenGap) chosen = col, chosenGap = gap;
        }
        return chosen;
    };
    if (bestBin < 0 || colourful < total * 0.06) {
        // a grey icon: a graphite chip under a light icon, a pearl one under a dark icon
        a.chip = pick(0.6, 0.07, {0.27, 0.20, 0.74, 0.82});
        return a;
    }
    // the bucket's own hue, refined by its neighbours
    qreal hx = 0, hy = 0, sw = 0, ss = 0;
    for (int d = -1; d <= 1; ++d) {
        const int b = (bestBin + d + Bins) % Bins;
        const qreal ang = (b + 0.5) / Bins * 2 * M_PI;
        hx += weight[b] * std::cos(ang), hy += weight[b] * std::sin(ang);
        sw += weight[b], ss += satSum[b];
    }
    qreal hue = std::atan2(hy, hx) / (2 * M_PI);
    if (hue < 0) hue += 1;
    const qreal sat = std::clamp(sw > 0 ? ss / sw * 0.78 : 0.4, 0.30, 0.68);
    a.chip = pick(hue, sat, {0.36, 0.29, 0.44, 0.23, 0.56, 0.66, 0.74});
    return a;
}

QImage ChipProvider::render(const QString &iconName, int px)
{
    QImage out(px, px, QImage::Format_ARGB32_Premultiplied);
    out.fill(Qt::transparent);
    const qreal D = px / Canvas, R = D / 2, c = px / 2.0;
    const QPointF centre(c, c);
    const QPointF away(-Light.x(), -Light.y());     // toward the lower right, where shadows fall

    const QImage probe = iconImage(iconName, 128);
    const Analysis a = analyse(probe);
    const QColor base = a.chip;
    const qreal faceR = R * 0.84;

    QPainter p(&out);
    p.setRenderHint(QPainter::Antialiasing);

    // 1. the chip's shadows on the felt: a long soft one away from the lamp, a short dark one where it stands
    {
        QImage sh(px, px, QImage::Format_ARGB32_Premultiplied);
        sh.fill(Qt::transparent);
        QPainter q(&sh);
        q.setRenderHint(QPainter::Antialiasing);
        q.setPen(Qt::NoPen);
        q.setBrush(QColor(0, 0, 0, 190));
        q.drawEllipse(centre + away * D * 0.115, R * 0.98, R * 0.98);
        q.end();
        boxBlur(sh, std::max(1, qRound(D * 0.040)));
        p.drawImage(0, 0, sh);
        QImage contact(px, px, QImage::Format_ARGB32_Premultiplied);
        contact.fill(Qt::transparent);
        QPainter k(&contact);
        k.setRenderHint(QPainter::Antialiasing);
        k.setPen(Qt::NoPen);
        k.setBrush(QColor(0, 0, 0, 150));
        k.drawEllipse(centre + away * D * 0.022, R, R);
        k.end();
        boxBlur(contact, std::max(1, qRound(D * 0.008)));
        p.drawImage(0, 0, contact);
    }

    // 2. the chip's thickness, seen on the side away from the lamp
    p.setPen(Qt::NoPen);
    p.setBrush(shade(base, -0.16, -0.05));
    p.drawEllipse(centre + away * D * 0.018, R, R);

    // 3. its top: the edge ring, a lighter tone of the chip, lit toward the lamp
    {
        const QColor edge = shade(base, 0.07, 0.04);
        QRadialGradient g(centre, R, centre + Light * R * 0.55);
        g.setColorAt(0, shade(edge, 0.12));
        g.setColorAt(0.55, edge);
        g.setColorAt(1, shade(edge, -0.12));
        p.setBrush(g);
        p.drawEllipse(centre, R, R);
        // a fine groove all round, between the edge and the face (one unbroken ring)
        p.setBrush(Qt::NoBrush);
        p.setPen(QPen(QColor(0, 0, 0, 55), std::max(1.0, D * 0.010)));
        p.drawEllipse(centre, R * 0.92, R * 0.92);
        p.setPen(QPen(QColor(255, 255, 255, 40), std::max(1.0, D * 0.008)));
        p.drawEllipse(centre + QPointF(0.5, 0.5) * D * 0.008, R * 0.92, R * 0.92);
    }
    // the edge's outline and its highlight: bright where it faces the lamp, dark where it turns away
    {
        p.setBrush(Qt::NoBrush);
        p.setPen(QPen(QColor(0, 0, 0, 90), std::max(1.0, D * 0.010)));
        p.drawEllipse(centre, R - D * 0.005, R - D * 0.005);
        QConicalGradient spec(centre, 0);
        // Qt's conical angles run counter-clockwise from 3 o'clock; the lamp is up-left (about 128°)
        spec.setColorAt(0.0, QColor(0, 0, 0, 40));
        spec.setColorAt(0.22, QColor(255, 255, 255, 30));
        spec.setColorAt(0.355, QColor(255, 255, 255, 190));
        spec.setColorAt(0.48, QColor(255, 255, 255, 40));
        spec.setColorAt(0.75, QColor(0, 0, 0, 70));
        spec.setColorAt(0.86, QColor(0, 0, 0, 80));
        spec.setColorAt(1.0, QColor(0, 0, 0, 40));
        p.setPen(QPen(QBrush(spec), std::max(1.0, D * 0.016)));
        p.drawEllipse(centre, R - D * 0.012, R - D * 0.012);
    }

    // 4. the face, sunk a little: the chip's colour, its rim on the lamp's side throwing a shadow into it
    {
        QPainterPath face;
        face.addEllipse(centre, faceR, faceR);
        QRadialGradient g(centre, faceR * 1.2, centre - Light * faceR * 0.35);
        g.setColorAt(0, shade(base, 0.04));
        g.setColorAt(1, shade(base, -0.06));
        p.setPen(Qt::NoPen);
        p.setBrush(g);
        p.drawPath(face);

        QImage inner(px, px, QImage::Format_ARGB32_Premultiplied);
        inner.fill(Qt::transparent);
        QPainter q(&inner);
        q.setRenderHint(QPainter::Antialiasing);
        q.fillRect(inner.rect(), QColor(0, 0, 0, 120));
        q.setCompositionMode(QPainter::CompositionMode_DestinationOut);
        q.setPen(Qt::NoPen);
        q.setBrush(Qt::black);
        q.drawEllipse(centre + away * D * 0.030, faceR * 0.98, faceR * 0.98);
        q.end();
        boxBlur(inner, std::max(1, qRound(D * 0.010)));
        p.save();
        p.setClipPath(face);
        p.drawImage(0, 0, inner);
        p.restore();
        // the lit lip on the far side of the hollow
        QConicalGradient lip(centre, 0);
        lip.setColorAt(0.0, QColor(255, 255, 255, 0));
        lip.setColorAt(0.70, QColor(255, 255, 255, 0));
        lip.setColorAt(0.855, QColor(255, 255, 255, 70));
        lip.setColorAt(1.0, QColor(255, 255, 255, 0));
        p.setBrush(Qt::NoBrush);
        p.setPen(QPen(QBrush(lip), std::max(1.0, D * 0.008)));
        p.drawEllipse(centre, faceR - D * 0.004, faceR - D * 0.004);
        p.setPen(QPen(QColor(0, 0, 0, 70), std::max(1.0, D * 0.008)));
        p.drawEllipse(centre, faceR, faceR);
    }

    // 5. the icon, fitted inside the face by where it really has paint (never cut by the round edge), and its shadow
    //    on the face, away from the lamp
    {
        const qreal byReach = faceR * 0.93 / a.reach;          // its farthest paint stays inside the face
        const qreal byExtent = faceR * 2 * 0.80 / a.extent;   // round icons don't fill the face to its rim
        const int side = std::max(8, int(std::floor(std::min(byReach, byExtent))));
        const QImage icon = iconImage(iconName, side);
        const QPointF at(c - side / 2.0, c - side / 2.0);

        QImage sh(px, px, QImage::Format_ARGB32_Premultiplied);
        sh.fill(Qt::transparent);
        QPainter q(&sh);
        q.drawImage(at + away * D * 0.040, silhouette(icon, 0.55));
        q.end();
        boxBlur(sh, std::max(1, qRound(D * 0.016)));
        QPainterPath top;
        top.addEllipse(centre, R * 0.98, R * 0.98);
        p.save();
        p.setClipPath(top);
        p.drawImage(0, 0, sh);
        p.restore();
        p.drawImage(at, icon);
    }
    p.end();
    return out;
}

QImage ChipProvider::requestImage(const QString &idIn, QSize *size, const QSize &requestedSize)
{
    const QString icon = QUrl::fromPercentEncoding(idIn.toUtf8());
    const int px = std::clamp(requestedSize.isValid() && requestedSize.width() > 0 ? requestedSize.width() : 160, 16, 1024);
    const QString key = icon + QLatin1Char('|') + QString::number(px);
    {
        QMutexLocker lock(&m_lock);
        const auto it = m_cache.constFind(key);
        if (it != m_cache.constEnd()) {
            if (size) *size = it->size();
            return *it;
        }
    }
    const QImage img = render(icon, px);
    {
        QMutexLocker lock(&m_lock);
        m_cache.insert(key, img);
    }
    if (size) *size = img.size();
    return img;
}
