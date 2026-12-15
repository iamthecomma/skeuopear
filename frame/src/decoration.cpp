// SPDX-License-Identifier: GPL-3.0-or-later
#include "decoration.h"
#include "button.h"
#include "paint.h"

#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/DecorationSettings>
#include <QElapsedTimer>
#include <QHoverEvent>
#include <QLoggingCategory>
#include <QPainter>
#include <QTimer>
#include <algorithm>

Q_DECLARE_LOGGING_CATEGORY(SKF)

namespace Skeuopear
{
using KDecoration3::DecorationButtonType;

// Frame paint timing ($SKEUOPEAR_FRAME_TIMING=1): every 300 paints, log mean/p50/p95/max in microseconds.
static void recordPaint(qint64 ns)
{
    static const bool on = qEnvironmentVariableIsSet("SKEUOPEAR_FRAME_TIMING");
    if (!on)
        return;
    static std::vector<qint64> samples;
    samples.push_back(ns);
    if (samples.size() < 300)
        return;
    std::sort(samples.begin(), samples.end());
    qint64 sum = 0;
    for (qint64 s : samples)
        sum += s;
    qCInfo(SKF, "paint-timing n=%zu mean_us=%.1f p50_us=%.1f p95_us=%.1f max_us=%.1f", samples.size(), sum / 1000.0 / samples.size(),
           samples[samples.size() / 2] / 1000.0, samples[samples.size() * 95 / 100] / 1000.0, samples.back() / 1000.0);
    samples.clear();
}

Decoration::Decoration(QObject *parent, const QVariantList &args)
    : KDecoration3::Decoration(parent, args)
{
}

Decoration::~Decoration() = default;

bool Decoration::flush() const
{
    return window()->isMaximized() && !m_recipe->keepMaximized;
}

qreal Decoration::bezel() const
{
    return flush() ? 0 : m_recipe->bezel;
}

void Decoration::pickRecipe()
{
    m_class = window()->windowClass();
    m_recipe = recipeFor(m_class);
}

std::array<Corner, 4> Decoration::corners() const
{
    auto c = m_recipe->corners;
    if (window()->isMaximized())
        for (auto &k : c)
            k.r = 0;
    return c;
}

bool Decoration::init()
{
    pickRecipe();
    auto *w = window();
    connect(w, &KDecoration3::DecoratedWindow::activeChanged, this, [this] {
        setShadow(shadowFor(m_recipe, window()->isActive()));
        updateShape();
        update();
    });
    connect(w, &KDecoration3::DecoratedWindow::captionChanged, this, [this] {
        // no windowClassChanged signal: a class that arrives after init is caught here
        if (window()->windowClass() != m_class) {
            pickRecipe();
            setShadow(shadowFor(m_recipe, window()->isActive()));
            setOpaque(m_recipe->opaque());
            m_barKey.clear();
            updateAll();
            return;
        }
        update(titleBar());
    });
    connect(w, &KDecoration3::DecoratedWindow::sizeChanged, this, &Decoration::updateAll);
    connect(w, &KDecoration3::DecoratedWindow::maximizedChanged, this, &Decoration::updateAll);
    connect(w, &KDecoration3::DecoratedWindow::shadedChanged, this, &Decoration::updateAll);
    connect(settings().get(), &KDecoration3::DecorationSettings::fontChanged, this, [this] {
        update();
    });
    connect(UserSettings::self(), &UserSettings::changed, this, [this] {
        pickRecipe();
        setShadow(shadowFor(m_recipe, window()->isActive()));
        m_barKey.clear();
        updateAll();
        repaintWholeFrame();
    });

    const Recipe &r = *m_recipe;
    if (r.recipeLayout) {
        m_left = new KDecoration3::DecorationButtonGroup(this);
        for (DecorationButtonType t : r.left)
            if (auto *b = Button::create(t, this, m_left))
                m_left->addButton(b);
        m_right = new KDecoration3::DecorationButtonGroup(this);
        for (DecorationButtonType t : r.right)
            if (auto *b = Button::create(t, this, m_right))
                m_right->addButton(b);
    } else {
        m_left = new KDecoration3::DecorationButtonGroup(KDecoration3::DecorationButtonGroup::Position::Left, this, &Button::create);
        m_right = new KDecoration3::DecorationButtonGroup(KDecoration3::DecorationButtonGroup::Position::Right, this, &Button::create);
    }
    m_left->setSpacing(r.gap - 2);
    m_right->setSpacing(r.gap - 2);
    setOpaque(r.opaque());
    setShadow(shadowFor(m_recipe, w->isActive()));
    updateAll();
    return true;
}

void Decoration::updateAll()
{
    updateBorders();
    updateLayout();
    updateShape();
    update();
}

// KWin repaints only part of the window when the corner radius changes: after 4 → 0 the 3 px outside the old bottom
// arc kept what was behind them (R2F, nested, bottom-right). Taking the outline item away and making it again damages
// its whole rect, i.e. the full frame; done on the next event-loop turn, after KWin has taken the new radius.
void Decoration::repaintWholeFrame()
{
    QTimer::singleShot(0, this, [this] {
        setBorderOutline(KDecoration3::BorderOutline());
        updateShape();
        update();
    });
}

void Decoration::updateBorders()
{
    const Recipe &r = *m_recipe;
    const qreal side = flush() ? 0 : 1, bz = bezel();
    setBorders(QMarginsF(r.border.left() * side + bz, r.titlebar + bz, r.border.right() * side + bz, r.border.bottom() * side + bz));
    const qreal ro = flush() ? 0 : r.resizeOnly;
    setResizeOnlyBorders(QMarginsF(ro, ro, ro, ro));
    setTitleBar(QRectF(0, 0, size().width(), r.titlebar));
}

void Decoration::updateLayout()
{
    const Recipe &r = *m_recipe;
    const qreal box = r.diameter + 2;
    const qreal y = std::round((r.titlebar - box) / 2);
    const qreal bz = bezel(); // the lights line up with the case side, not the bezel
    m_left->setPos(QPointF(r.inset - 1 + borderLeft() - bz, y));
    m_right->setPos(QPointF(size().width() - borderRight() + bz - (r.inset - 1) - m_right->geometry().width(), y));
}

void Decoration::updateShape()
{
    const Recipe &r = *m_recipe;
    const auto c = corners();
    KDecoration3::BorderRadius radius(c[0].clipRadius(), c[1].clipRadius(), c[2].clipRadius(), c[3].clipRadius());
    setBorderRadius(radius);
    const StateSpec &st = r.state(window()->isActive());
    if (r.hairline > 0 && st.hairline.isValid() && !flush())
        setBorderOutline(KDecoration3::BorderOutline(r.hairline, st.hairline, radius));
    else
        setBorderOutline(KDecoration3::BorderOutline());
    if (r.blur) {
        const QPainterPath shape = framePath(rect(), c);
        QPainterPath bar;
        bar.addRect(QRectF(0, 0, size().width(), borderTop()));
        setBlurRegion(QRegion(shape.intersected(bar).toFillPolygon().toPolygon()));
    }
}

void Decoration::setGroupHover(bool on)
{
    if (on == m_groupHover)
        return;
    m_groupHover = on;
    update(m_left->geometry().adjusted(-2, -2, 2, 2));
    update(m_right->geometry().adjusted(-2, -2, 2, 2));
}

void Decoration::hoverMoveEvent(QHoverEvent *event)
{
    KDecoration3::Decoration::hoverMoveEvent(event);
    if (m_recipe->hoverGroup)
        setGroupHover(m_left->geometry().adjusted(-3, -3, 3, 3).contains(event->position())
                      || m_right->geometry().adjusted(-3, -3, 3, 3).contains(event->position()));
}

void Decoration::hoverLeaveEvent(QHoverEvent *event)
{
    KDecoration3::Decoration::hoverLeaveEvent(event);
    setGroupHover(false);
}

void Decoration::paint(QPainter *p, const QRectF &repaintArea)
{
    QElapsedTimer timer;
    timer.start();
    const Recipe &r = *m_recipe;
    const bool act = window()->isActive();
    const StateSpec &st = r.state(act);
    const QRectF frame = rect();
    const auto c = corners();
    const QPainterPath shape = framePath(frame, c);
    const QRectF barRect(0, 0, frame.width(), r.titlebar);

    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setPen(Qt::NoPen);

    if (r.crt.on) {
        const QRectF client(borderLeft(), borderTop(), frame.width() - borderLeft() - borderRight(),
                            frame.height() - borderTop() - borderBottom());
        drawCrtCase(p, r, act, frame, c, client);
    } else {
    // side/bottom borders (the client covers the middle)
    if (borderLeft() > 0 || borderRight() > 0 || borderBottom() > 0) {
        QPainterPath below;
        below.addRect(QRectF(0, barRect.bottom(), frame.width(), frame.height() - barRect.height()));
        p->fillPath(shape.intersected(below), st.body);
    }

    // title bar: rendered once per width/state into an image, then filled into the (anti-aliased) frame shape
    const qreal dpr = p->device() ? p->device()->devicePixelRatioF() : 1.0;
    const QString key = QStringLiteral("%1|%2|%3|%4").arg(barRect.width()).arg(barRect.height()).arg(act).arg(dpr);
    if (key != m_barKey) {
        m_bar = QImage((barRect.size() * dpr).toSize(), QImage::Format_ARGB32_Premultiplied);
        m_bar.setDevicePixelRatio(dpr);
        m_bar.fill(Qt::transparent);
        QPainter bp(&m_bar);
        fillPaint(&bp, barRect, st.barFill, r.file);
        if (st.highlight.isValid())
            bp.fillRect(QRectF(0, 0, barRect.width(), 1), st.highlight);
        if (st.line.isValid() && st.line.alpha() > 0)
            bp.fillRect(QRectF(0, barRect.height() - 1, barRect.width(), 1), st.line);
        bp.end();
        m_barKey = key;
    }
    QPainterPath barPath;
    barPath.addRect(barRect);
    p->setOpacity(st.barAlpha);
    p->setBrush(QBrush(m_bar));
    p->drawPath(shape.intersected(barPath));
    p->setOpacity(1);
    drawOrnaments(p, r, act, frame, OrnamentLayer::Bar);
    }
    p->restore();

    // title
    if (repaintArea.intersects(barRect)) {
        QFont f = settings()->font();
        if (!r.titleFamily.isEmpty())
            f.setFamily(r.titleFamily);
        f.setPixelSize(qRound(r.titlePx));
        f.setWeight(QFont::Weight(r.titleWeight));
        p->setFont(f);
        const qreal leftEdge = m_left->geometry().right() + r.gap, rightEdge = m_right->buttons().isEmpty()
            ? frame.width() - r.gap
            : m_right->geometry().left() - r.gap;
        const QString text = p->fontMetrics().elidedText(window()->caption(), Qt::ElideMiddle, int(rightEdge - leftEdge));
        const qreal tw = p->fontMetrics().horizontalAdvance(text);
        qreal x = r.titleAlign == QLatin1String("left") ? leftEdge : (frame.width() - tw) / 2;
        x = std::clamp(x, leftEdge, std::max(leftEdge, rightEdge - tw));
        const QRectF tr(x, 0, tw + 1, barRect.height());
        if (r.titleShadow.alpha() > 0 && r.titleShadowDy != 0) {
            p->setPen(r.titleShadow);
            p->drawText(tr.translated(0, r.titleShadowDy), Qt::AlignLeft | Qt::AlignVCenter, text);
        }
        p->setPen(st.title);
        p->drawText(tr, Qt::AlignLeft | Qt::AlignVCenter, text);
    }

    m_left->paint(p, repaintArea);
    m_right->paint(p, repaintArea);
    recordPaint(timer.nsecsElapsed());
}

} // namespace Skeuopear
