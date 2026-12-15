// SPDX-License-Identifier: GPL-3.0-or-later
#include "button.h"
#include "decoration.h"
#include "paint.h"

#include <KDecoration3/DecoratedWindow>

namespace Skeuopear
{
using KDecoration3::DecorationButtonType;

Button::Button(DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent)
    : KDecoration3::DecorationButton(type, decoration, parent)
{
    auto *d = static_cast<Decoration *>(decoration);
    const qreal box = d->recipe().diameter + 2; // bead + socket ring
    setGeometry(QRectF(0, 0, box, box));
    connect(this, &DecorationButton::hoveredChanged, decoration, [decoration] {
        decoration->update();
    });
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
    drawBead(painter, geometry(), d->recipe(), kind, st, hot && isEnabled());
}

} // namespace Skeuopear
