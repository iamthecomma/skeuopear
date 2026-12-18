// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
#include "skeuopearface.h"
#include "skeuopeartokens.h"

#include <QLinearGradient>
#include <QPainterPath>
#include <cmath>

namespace Skeuopear::Face
{
using namespace Skeuopear::Tokens;

namespace
{
QColor withAlpha(QColor c, qreal a)
{
    c.setAlphaF(a);
    return c;
}

QColor mix(const QColor &a, const QColor &b, qreal t)
{
    return QColor::fromRgbF(a.redF() + (b.redF() - a.redF()) * t, a.greenF() + (b.greenF() - a.greenF()) * t,
                            a.blueF() + (b.blueF() - a.blueF()) * t, a.alphaF() + (b.alphaF() - a.alphaF()) * t);
}

// tokens.derive.hover: the normal face mixed 8 % toward white
QColor hover(const QColor &c, bool on)
{
    return on ? mix(c, Qt::white, 0.08) : c;
}

QPainterPath roundedPath(const QRectF &r, qreal radius, bool left = true, bool right = true)
{
    QPainterPath p;
    const qreal rl = left ? radius : 0, rr = right ? radius : 0;
    p.moveTo(r.left() + rl, r.top());
    p.lineTo(r.right() - rr, r.top());
    if (rr > 0)
        p.arcTo(QRectF(r.right() - 2 * rr, r.top(), 2 * rr, 2 * rr), 90, -90);
    p.lineTo(r.right(), r.bottom() - rr);
    if (rr > 0)
        p.arcTo(QRectF(r.right() - 2 * rr, r.bottom() - 2 * rr, 2 * rr, 2 * rr), 0, -90);
    p.lineTo(r.left() + rl, r.bottom());
    if (rl > 0)
        p.arcTo(QRectF(r.left(), r.bottom() - 2 * rl, 2 * rl, 2 * rl), 270, -90);
    p.lineTo(r.left(), r.top() + rl);
    if (rl > 0)
        p.arcTo(QRectF(r.left(), r.top(), 2 * rl, 2 * rl), 180, -90);
    p.closeSubpath();
    return p;
}

void paintFace(QPainter *painter, const QRectF &rect, qreal radius, Kind kind, const State &state, bool etch, bool left, bool right)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    if (!state.enabled)
        painter->setOpacity(painter->opacity() * 0.45); // tokens.derive.disabled
    // outer rect is the edge; the etch sits one px lower, outside
    const QRectF outer = rect.adjusted(0, 0, 0, etch ? -1 : 0);
    if (etch) {
        painter->setPen(Qt::NoPen);
        painter->setBrush(withAlpha(Qt::white, controlEtchBelowAlpha));
        painter->drawPath(roundedPath(outer.translated(0, 1), radius, left, right));
    }
    // edge
    QColor edge = kind == Kind::Default ? accentEdge : withAlpha(controlEdge, controlEdgeAlpha);
    painter->setBrush(edge);
    painter->drawPath(roundedPath(outer, radius, left, right));
    // face
    const QRectF inner = outer.adjusted(left ? 1 : 0, 1, right ? -1 : 0, -1);
    QLinearGradient g(inner.topLeft(), inner.bottomLeft());
    g.setColorAt(0, faceTop(kind, state));
    g.setColorAt(1, faceBottom(kind, state));
    painter->setBrush(g);
    const qreal ir = std::max<qreal>(0, radius - 1);
    painter->drawPath(roundedPath(inner, ir, left, right));
    // gloss: one light line at the top of the face
    if (kind != Kind::Pressed && kind != Kind::Selected) {
        const qreal gloss = kind == Kind::Default ? accentGlossTop : controlGlossTop;
        painter->setBrush(Qt::NoBrush);
        painter->setPen(QPen(withAlpha(Qt::white, gloss), 1));
        painter->drawLine(QPointF(inner.left() + (left ? ir : 0), inner.top() + 0.5), QPointF(inner.right() - (right ? ir : 0), inner.top() + 0.5));
    } else {
        // pressed: a soft inner shadow under the top edge
        painter->setPen(QPen(withAlpha(Qt::black, 0.25), 1));
        painter->drawLine(QPointF(inner.left() + (left ? ir : 0), inner.top() + 0.5), QPointF(inner.right() - (right ? ir : 0), inner.top() + 0.5));
    }
    painter->restore();
}
}

QColor faceTop(Kind kind, const State &s)
{
    switch (kind) {
    case Kind::Default:
        return s.activeWindow ? hover(accentFaceTop, s.hovered) : controlFaceDefaultInactiveTop;
    case Kind::Pressed:
        return controlFacePressedTop;
    case Kind::Selected:
        return controlFaceSelectedTop;
    case Kind::Band:
        return hover(controlFaceBandTop, s.hovered);
    case Kind::Control:
    default:
        return s.activeWindow ? hover(controlFaceTop, s.hovered) : controlFaceInactiveTop;
    }
}

QColor faceBottom(Kind kind, const State &s)
{
    switch (kind) {
    case Kind::Default:
        return s.activeWindow ? hover(accentFaceBottom, s.hovered) : controlFaceDefaultInactiveBottom;
    case Kind::Pressed:
        return controlFacePressedBottom;
    case Kind::Selected:
        return controlFaceSelectedBottom;
    case Kind::Band:
        return hover(controlFaceBandBottom, s.hovered);
    case Kind::Control:
    default:
        return s.activeWindow ? hover(controlFaceBottom, s.hovered) : controlFaceInactiveBottom;
    }
}

QColor textColor(Kind kind, bool enabled)
{
    QColor c = kind == Kind::Default ? textOnAccent : controlText;
    if (!enabled)
        c.setAlphaF(0.45);
    return c;
}

void face(QPainter *painter, const QRectF &rect, qreal radius, Kind kind, const State &state, bool etch)
{
    paintFace(painter, rect, radius, kind, state, etch, true, true);
}

void segment(QPainter *painter, const QRectF &rect, qreal radius, Kind kind, const State &state, bool roundLeft, bool roundRight, bool separatorRight)
{
    paintFace(painter, rect, radius, kind, state, true, roundLeft, roundRight);
    if (separatorRight) {
        painter->save();
        painter->setPen(QPen(withAlpha(controlEdge, controlEdgeAlpha), 1));
        const qreal x = std::floor(rect.right()) + 0.5;
        painter->drawLine(QPointF(x, rect.top() + 1), QPointF(x, rect.bottom() - 2));
        painter->restore();
    }
}

void field(QPainter *painter, const QRectF &rect, qreal radius, bool enabled, bool focused)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, radius > 0);
    const QRectF outer = rect.adjusted(0, 0, 0, -1);
    painter->setPen(Qt::NoPen);
    painter->setBrush(withAlpha(Qt::white, fieldEtchBelowAlpha));
    painter->drawPath(roundedPath(outer.translated(0, 1), radius));
    painter->setBrush(withAlpha(Qt::black, fieldEdgeAlpha));
    painter->drawPath(roundedPath(outer, radius));
    const QRectF inner = outer.adjusted(1, 1, -1, -1);
    QColor bg = fieldBg;
    if (!enabled)
        bg = mix(bg, windowBody, 0.5);
    painter->setBrush(bg);
    const qreal ir = std::max<qreal>(0, radius - 1);
    painter->drawPath(roundedPath(inner, ir));
    // inner shadow: dark line under the top edge fading over 2 px
    painter->setClipPath(roundedPath(inner, ir));
    QLinearGradient g(inner.topLeft(), inner.topLeft() + QPointF(0, 3));
    g.setColorAt(0, withAlpha(Qt::black, fieldInnerShadowAlpha));
    g.setColorAt(1, withAlpha(Qt::black, 0));
    painter->fillRect(QRectF(inner.left(), inner.top(), inner.width(), 3), g);
    painter->restore();
    if (focused)
        focusRing(painter, outer, radius);
}

void focusRing(QPainter *painter, const QRectF &rect, qreal radius)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    painter->setBrush(Qt::NoBrush);
    // ring lies over the edge and 2 px inward: never spills onto neighbours (D1 settings gap "focus ring overlapping")
    painter->setPen(QPen(withAlpha(accentFocusRing, accentFocusRingAlpha), 2));
    const QRectF r = rect.adjusted(1, 1, -1, -1);
    painter->drawPath(roundedPath(r, std::max<qreal>(0, radius - 0.5)));
    painter->restore();
}

void track(QPainter *painter, const QRectF &rect, qreal radius)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    painter->setPen(Qt::NoPen);
    painter->setBrush(withAlpha(Qt::white, controlEtchBelowAlpha));
    painter->drawRoundedRect(rect.translated(0, 1), radius, radius);
    painter->setBrush(withAlpha(Qt::black, trackEdgeAlpha));
    painter->drawRoundedRect(rect, radius, radius);
    QLinearGradient g(rect.topLeft(), rect.bottomLeft());
    g.setColorAt(0, trackBgTop);
    g.setColorAt(1, trackBgBottom);
    painter->setBrush(g);
    const QRectF inner = rect.adjusted(1, 1, -1, -1);
    const qreal ir = std::max<qreal>(0, radius - 1);
    painter->drawRoundedRect(inner, ir, ir);
    painter->restore();
}

void trackFill(QPainter *painter, const QRectF &rect, qreal radius, bool enabled)
{
    if (rect.width() < 1 || rect.height() < 1)
        return;
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    if (!enabled)
        painter->setOpacity(painter->opacity() * 0.45);
    painter->setPen(Qt::NoPen);
    painter->setBrush(accentEdge);
    painter->drawRoundedRect(rect, radius, radius);
    QLinearGradient g(rect.topLeft(), rect.bottomLeft());
    g.setColorAt(0, accentFaceTop);
    g.setColorAt(1, accentFaceBottom);
    painter->setBrush(g);
    const qreal ir = std::max<qreal>(0, radius - 1);
    painter->drawRoundedRect(rect.adjusted(1, 1, -1, -1), ir, ir);
    painter->restore();
}

void knob(QPainter *painter, const QRectF &rect, const State &state, bool pressed)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    if (!state.enabled)
        painter->setOpacity(painter->opacity() * 0.45);
    const qreal d = std::min(rect.width(), rect.height());
    const QRectF r(rect.center().x() - d / 2, rect.center().y() - d / 2, d, d);
    painter->setPen(Qt::NoPen);
    // drop shadow
    painter->setBrush(withAlpha(Qt::black, 0.35));
    painter->drawEllipse(r.translated(0, 1));
    painter->setBrush(withAlpha(knobEdge, knobEdgeAlpha));
    painter->drawEllipse(r);
    QLinearGradient g(r.topLeft(), r.bottomLeft());
    g.setColorAt(0, pressed ? knobFaceBottom : hover(knobFaceTop, state.hovered));
    g.setColorAt(1, pressed ? knobFaceTop : hover(knobFaceBottom, state.hovered));
    painter->setBrush(g);
    painter->drawEllipse(r.adjusted(1, 1, -1, -1));
    painter->setBrush(Qt::NoBrush);
    painter->setPen(QPen(withAlpha(Qt::white, controlGlossTop * 1.5), 1));
    painter->drawArc(r.adjusted(1.5, 1.5, -1.5, -1.5), 40 * 16, 100 * 16);
    painter->restore();
}

void scrollThumb(QPainter *painter, const QRectF &rect, bool hovered)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    painter->setPen(Qt::NoPen);
    painter->setBrush(withAlpha(scrollbarThumb, hovered ? scrollbarThumbAlphaHover : scrollbarThumbAlpha));
    const qreal r = std::min(rect.width(), rect.height()) / 2;
    painter->drawRoundedRect(rect, r, r);
    painter->restore();
}

namespace
{
// rounded rect whose corners on `flat` edges are square
QPainterPath panelPath(const QRectF &r, qreal radius, Qt::Edges flat)
{
    QPainterPath path;
    if (radius <= 0 || flat == Qt::Edges()) {
        path.addRoundedRect(r, radius, radius);
        return path;
    }
    const bool tl = !(flat & (Qt::TopEdge | Qt::LeftEdge)), tr = !(flat & (Qt::TopEdge | Qt::RightEdge));
    const bool br = !(flat & (Qt::BottomEdge | Qt::RightEdge)), bl = !(flat & (Qt::BottomEdge | Qt::LeftEdge));
    const qreal d = 2 * radius;
    path.moveTo(r.left() + (tl ? radius : 0), r.top());
    path.lineTo(r.right() - (tr ? radius : 0), r.top());
    if (tr) path.arcTo(QRectF(r.right() - d, r.top(), d, d), 90, -90);
    path.lineTo(r.right(), r.bottom() - (br ? radius : 0));
    if (br) path.arcTo(QRectF(r.right() - d, r.bottom() - d, d, d), 0, -90);
    path.lineTo(r.left() + (bl ? radius : 0), r.bottom());
    if (bl) path.arcTo(QRectF(r.left(), r.bottom() - d, d, d), 270, -90);
    path.lineTo(r.left(), r.top() + (tl ? radius : 0));
    if (tl) path.arcTo(QRectF(r.left(), r.top(), d, d), 180, -90);
    path.closeSubpath();
    return path;
}
}

void menuPanel(QPainter *painter, const QRectF &rect, bool hasAlpha, Qt::Edges flatEdges)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, hasAlpha);
    const qreal radius = hasAlpha ? radiusMenu : 0;
    painter->setPen(Qt::NoPen);
    painter->setBrush(withAlpha(menuEdge, menuEdgeAlpha));
    painter->drawPath(panelPath(rect, radius, flatEdges));
    painter->setBrush(withAlpha(menuBg, hasAlpha ? menuBgAlpha : 1.0));
    const QRectF inner = rect.adjusted(1, flatEdges & Qt::TopEdge ? 0 : 1, -1, -1);
    const qreal ir = std::max<qreal>(0, radius - 1);
    painter->drawPath(panelPath(inner, ir, flatEdges));
    if (!(flatEdges & Qt::TopEdge)) { // a menu hanging from the bar has no lit top edge: it continues the bar
        painter->setPen(QPen(withAlpha(Qt::white, menuTopHairlineAlpha), 1));
        painter->drawLine(QPointF(inner.left() + ir, inner.top() + 0.5), QPointF(inner.right() - ir, inner.top() + 0.5));
    }
    painter->restore();
}

void menuHighlight(QPainter *painter, const QRectF &rect)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    painter->setPen(Qt::NoPen);
    QLinearGradient g(rect.topLeft(), rect.bottomLeft());
    g.setColorAt(0, accentFaceTop);
    g.setColorAt(1, accentFaceBottom);
    painter->setBrush(g);
    painter->drawRoundedRect(rect, radiusMenuItem, radiusMenuItem);
    painter->restore();
}

void groupPanel(QPainter *painter, const QRectF &rect)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    painter->setBrush(withAlpha(Qt::black, groupboxBgAlpha + 0.06));
    painter->setPen(QPen(withAlpha(Qt::white, groupboxEdgeAlpha), 1));
    const QRectF r = rect.adjusted(0.5, 0.5, -0.5, -0.5);
    painter->drawRoundedRect(r, radiusGroupbox, radiusGroupbox);
    painter->restore();
}

void documentTab(QPainter *painter, const QRectF &rect, bool selected, bool hovered, bool last)
{
    painter->save();
    painter->fillRect(rect, selected ? terminalTabSelected : hover(terminalTab, hovered));
    painter->setPen(terminalTabDivider);
    if (!last)
        painter->drawLine(QPointF(rect.right() + 0.5 - 1, rect.top()), QPointF(rect.right() + 0.5 - 1, rect.bottom()));
    if (!selected)
        painter->drawLine(QPointF(rect.left(), rect.bottom() + 0.5 - 1), QPointF(rect.right(), rect.bottom() + 0.5 - 1));
    painter->setPen(withAlpha(Qt::black, 0.35));
    painter->drawLine(QPointF(rect.left(), rect.top() + 0.5), QPointF(rect.right(), rect.top() + 0.5));
    painter->restore();
}

void tooltipPanel(QPainter *painter, const QRectF &rect)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);
    painter->setPen(Qt::NoPen);
    painter->setBrush(withAlpha(tooltipEdge, tooltipEdgeAlpha));
    painter->drawRoundedRect(rect, radiusTooltip, radiusTooltip);
    QLinearGradient g(rect.topLeft(), rect.bottomLeft());
    g.setColorAt(0, tooltipBgTop);
    g.setColorAt(1, tooltipBgBottom);
    painter->setBrush(g);
    painter->drawRoundedRect(rect.adjusted(1, 1, -1, -1), radiusTooltip - 1, radiusTooltip - 1);
    painter->restore();
}

void headerSection(QPainter *painter, const QRectF &rect, bool sorted, bool lastSection)
{
    painter->save();
    QLinearGradient g(rect.topLeft(), rect.bottomLeft());
    g.setColorAt(0, sorted ? headerSortedTop : headerFaceTop);
    g.setColorAt(1, sorted ? headerSortedBottom : headerFaceBottom);
    painter->fillRect(rect, g);
    painter->setPen(headerEdge);
    painter->drawLine(QPointF(rect.left(), rect.bottom() + 0.5 - 1), QPointF(rect.right(), rect.bottom() + 0.5 - 1));
    if (!lastSection)
        painter->drawLine(QPointF(rect.right() + 0.5 - 1, rect.top() + 3), QPointF(rect.right() + 0.5 - 1, rect.bottom() - 3));
    painter->setPen(withAlpha(Qt::white, 0.07));
    painter->drawLine(QPointF(rect.left(), rect.top() + 0.5), QPointF(rect.right(), rect.top() + 0.5));
    painter->restore();
}

void selection(QPainter *painter, const QRectF &rect, bool active, qreal radius)
{
    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, radius > 0);
    painter->setPen(Qt::NoPen);
    QLinearGradient g(rect.topLeft(), rect.bottomLeft());
    g.setColorAt(0, active ? selectionActiveTop : selectionInactiveTop);
    g.setColorAt(1, active ? selectionActiveBottom : selectionInactiveBottom);
    painter->setBrush(g);
    painter->drawRoundedRect(rect, radius, radius);
    painter->setPen(QPen(withAlpha(Qt::white, selectionTopLineAlpha), 1));
    painter->drawLine(QPointF(rect.left() + radius, rect.top() + 0.5), QPointF(rect.right() - radius, rect.top() + 0.5));
    painter->restore();
}

int capCentreOffset(const QRectF &rect, const QFontMetricsF &fm)
{
    // where Qt::AlignVCenter puts the baseline: text box (ascent + descent) centred, Qt rounds the box top
    const qreal boxTop = rect.top() + std::floor((rect.height() - fm.height()) / 2.0);
    const qreal qtBaseline = boxTop + fm.ascent();
    // where the capitals are centred: baseline = middle + capHeight / 2, on a whole pixel
    const qreal wanted = std::round(rect.top() + rect.height() / 2.0 + fm.capHeight() / 2.0);
    return int(std::round(wanted - qtBaseline));
}
}
