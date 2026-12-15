// SPDX-License-Identifier: GPL-3.0-or-later
#include "button.h"
#include "decoration.h"
#include "paint.h"

#include <KDecoration3/DecoratedWindow>
#include <algorithm>

namespace Skeuopear
{
using KDecoration3::DecorationButtonType;

Button::Button(DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent)
    : KDecoration3::DecorationButton(type, decoration, parent)
{
    auto *d = static_cast<Decoration *>(decoration);
    const qreal box = d->recipe().diameter + 2; // bead + socket ring
    setGeometry(QRectF(0, 0, box, box));
    // No button tooltips (decided, R1D limit): KDecoration asks KWin for one on every hover (its own hoveredChanged slot,
    // connected in the base constructor, so it runs before this one); KWin waits its wake-up delay before showing it,
    // and the hide request below cancels it. Hover and clicks are untouched.
    connect(this, &DecorationButton::hoveredChanged, decoration, [this, decoration](bool hovered) {
        if (hovered && !m_standalone)
            decoration->requestHideToolTip();
        decoration->update();
    });
}

Button::Button(QObject *parent, const QVariantList &args)
    : Button(args.at(0).value<DecorationButtonType>(), args.at(1).value<KDecoration3::Decoration *>(), parent)
{
    m_standalone = true;
}

KDecoration3::DecorationButton *Button::create(DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent)
{
    switch (type) {
    case DecorationButtonType::Close:
    case DecorationButtonType::Minimize:
    case DecorationButtonType::Maximize:
        return new Button(type, decoration, parent);
    default:
        return nullptr; // the prototype draws the three window buttons only
    }
}

void Button::paint(QPainter *painter, const QRectF &repaintArea)
{
    Q_UNUSED(repaintArea)
    if (!isVisible())
        return;
    auto *d = static_cast<Decoration *>(decoration());
    const bool active = d->window()->isActive();
    const QString kind = type() == DecorationButtonType::Close ? QStringLiteral("close")
        : type() == DecorationButtonType::Minimize             ? QStringLiteral("minimize")
                                                               : QStringLiteral("maximize");
    const bool hot = d->groupHovered() || isHovered() || isPressed();
    BeadState st = BeadState::Normal;
    if (!isEnabled())
        st = BeadState::Disabled;
    else if (isPressed())
        st = BeadState::Pressed;
    else if (!active)
        st = hot ? BeadState::InactiveHover : BeadState::Inactive;
    if (m_standalone) { // gtkconfig hands us any square (50 units): scale the bead + socket to fill it
        const qreal s = d->recipe().diameter + 2;
        const QRectF g = geometry();
        const qreal k = std::min(g.width(), g.height()) / s;
        painter->save();
        painter->translate(g.center());
        painter->scale(k, k);
        drawBead(painter, QRectF(-s / 2, -s / 2, s, s), d->recipe(), kind, st, hot && isEnabled());
        painter->restore();
        return;
    }
    drawBead(painter, geometry(), d->recipe(), kind, st, hot && isEnabled());
}

} // namespace Skeuopear
