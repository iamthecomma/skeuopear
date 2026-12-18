// SPDX-License-Identifier: GPL-3.0-or-later
#include "button.h"
#include "decoration.h"
#include "paint.h"

#include <KDecoration3/DecoratedWindow>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCallWatcher>
#include <QDBusPendingReply>
#include <QMouseEvent>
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
    // Green = full screen, as on the Mac (SK1 sozinho.3; user 2026-12-18 "the green button must go full screen, double click
    // on the window must maximize"). KDecoration3 has no full-screen request and KWin's MaximizeButtonLeftClickCommand
    // ignores "FullScreen" (SPACES1 nested probe, 6.8.4), so the public route is our KWin script skeuopear-fullscreen:
    // its global shortcut full-screens the window under the pointer (this one: the click is on its button). Replace the
    // base class's clicked -> requestToggleMaximization connection with ours.
    if (type == DecorationButtonType::Maximize) {
        disconnect(this, &DecorationButton::clicked, decoration, nullptr);
        connect(this, &DecorationButton::clicked, this, &Button::greenClicked, Qt::QueuedConnection);
    }
}

void Button::mousePressEvent(QMouseEvent *event)
{
    m_optionClick = event->modifiers() & Qt::AltModifier;
    KDecoration3::DecorationButton::mousePressEvent(event);
}

void Button::greenClicked(Qt::MouseButton button)
{
    KDecoration3::Decoration *d = decoration();
    if (!d)
        return;
    // Option-click (Alt) = maximise ("zoom" on the Mac); middle/right keep KWin's vertical/horizontal maximise
    if (button != Qt::LeftButton || m_optionClick) {
        d->requestToggleMaximization(button);
        return;
    }
    // Asynchronous calls only: KWin's own process answers both (it hosts the scripting and kglobalaccel services), a
    // blocking call from inside KWin would wait for itself. Script not loaded (switched off) -> stock maximise.
    QDBusMessage loaded = QDBusMessage::createMethodCall(QStringLiteral("org.kde.KWin"), QStringLiteral("/Scripting"),
                                                         QStringLiteral("org.kde.kwin.Scripting"), QStringLiteral("isScriptLoaded"));
    loaded << QStringLiteral("skeuopear-fullscreen");
    auto *watch = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(loaded), this);
    connect(watch, &QDBusPendingCallWatcher::finished, this, [this, button](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        const QDBusPendingReply<bool> reply = *w;
        if (reply.isValid() && reply.value()) {
            QDBusMessage invoke = QDBusMessage::createMethodCall(QStringLiteral("org.kde.kglobalaccel"), QStringLiteral("/component/kwin"),
                                                                 QStringLiteral("org.kde.kglobalaccel.Component"), QStringLiteral("invokeShortcut"));
            invoke << QStringLiteral("Skeuopear Full Screen: green button");
            QDBusConnection::sessionBus().asyncCall(invoke);
        } else if (KDecoration3::Decoration *d = decoration()) {
            d->requestToggleMaximization(button);
        }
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
