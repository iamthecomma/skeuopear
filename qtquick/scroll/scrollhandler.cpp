// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
#include "scrollhandler.h"
#include <QGuiApplication>
#include <QQmlComponent>
#include <QQmlEngine>
#include <QQmlListReference>
#include <QQuickWindow>
#include <QSettings>
#include <QStandardPaths>
#include <QStyleHints>
#include <QWheelEvent>
#include <cmath>

ScrollHandler::ScrollHandler(QObject *parent)
    : QObject(parent)
    , m_scroller(&m_params)
{
    m_clock.start();
    /* personal switches + SmoothScroll, read once (prototype; the shipped one shares the Widgets KConfigWatcher) */
    const QString own = QStandardPaths::locate(QStandardPaths::GenericConfigLocation, QStringLiteral("skeuopearrc"));
    if (!own.isEmpty()) {
        QSettings s(own, QSettings::IniFormat);
        m_params.momentum = s.value(QStringLiteral("Scrolling/Momentum"), true).toBool();
        m_params.bounce = m_params.momentum && s.value(QStringLiteral("Scrolling/Bounce"), true).toBool();
    }
    const QString kg = QStandardPaths::locate(QStandardPaths::GenericConfigLocation, QStringLiteral("kdeglobals"));
    if (!kg.isEmpty())
        m_params.smoothWheel = QSettings(kg, QSettings::IniFormat).value(QStringLiteral("KDE/SmoothScroll"), true).toBool();
    m_scroller.setClock(this);
    m_scroller.onApply = [this] { apply(); };
    m_gap.setSingleShot(true);
    connect(&m_gap, &QTimer::timeout, this, [this] { m_scroller.gapTimeout(m_clock.elapsed()); });
}

void ScrollHandler::setTarget(QQuickItem *t)
{
    if (t == m_target)
        return;
    if (m_target)
        m_target->removeEventFilter(this);
    m_target = t;
    if (t) {
        t->installEventFilter(this);
        connect(t, &QQuickItem::windowChanged, this, &ScrollHandler::attachWindow);
        connect(t, &QQuickItem::destroyed, this, [this] { m_target = nullptr; });
        attachWindow();
    }
    Q_EMIT targetChanged();
}

void ScrollHandler::attachWindow()
{
    if (m_window)
        disconnect(m_window, nullptr, this, nullptr);
    m_window = m_target ? m_target->window() : nullptr;
    if (m_window)
        connect(m_window, &QQuickWindow::afterAnimating, this, &ScrollHandler::frame);
}

void ScrollHandler::request()
{
    if (m_pending)
        return;
    m_pending = true;
    if (m_lastFrame < 0)
        m_lastFrame = m_clock.elapsed() - 16;
    if (m_window)
        m_window->update();
}

void ScrollHandler::frame()
{
    if (!m_pending)
        return;
    m_pending = false;
    const qint64 now = m_clock.elapsed();
    const double dt = (now - m_lastFrame) / 1000.0;
    m_lastFrame = now;
    sync();
    m_scroller.tick(dt);
    if (!m_pending)
        m_lastFrame = -1;
}

/* Flickable bounds without our offset; contentX/Y moved by someone else (keys, bar, touch flick) = drop our motion */
void ScrollHandler::sync()
{
    if (!m_target)
        return;
    QQuickItem *f = m_target;
    const qreal oy = f->property("originY").toReal(), ox = f->property("originX").toReal();
    const double lo[2] = {ox - f->property("leftMargin").toReal(), oy - f->property("topMargin").toReal()};
    const double hi[2] = {ox + f->property("contentWidth").toReal() - f->width() + f->property("rightMargin").toReal(),
                          oy + f->property("contentHeight").toReal() - f->height() + f->property("bottomMargin").toReal()};
    const double view[2] = {f->width(), f->height()};
    const double val[2] = {f->property("contentX").toReal(), f->property("contentY").toReal()};
    for (int i = 0; i < 2; ++i) {
        auto &a = m_scroller.axis(i);
        a.setBounds(lo[i], qMax(lo[i], hi[i]), view[i]);
        if (a.mode() == skeuoscroll::Axis::Idle || std::abs(val[i] - m_lastSet[i]) > 0.6)
            a.syncExternal(val[i]);
        m_scroller.setGain(i, 3.2); // Dolphin's speed at its default zoom (patch stockFactor for Qt Quick)
        m_scroller.setNotch(i, 20.0 * QGuiApplication::styleHints()->wheelScrollLines()); // Kirigami's WheelHandler step
    }
}

void ScrollHandler::apply()
{
    if (!m_target)
        return;
    const auto &x = m_scroller.axis(0), &y = m_scroller.axis(1);
    if (x.scrollable()) { m_lastSet[0] = x.position(); m_target->setProperty("contentX", x.position()); }
    if (y.scrollable()) { m_lastSet[1] = y.position(); m_target->setProperty("contentY", y.position()); }
    const qreal ox = std::round(x.overshoot()), oy = std::round(y.overshoot());
    if (ox != m_over[0] || oy != m_over[1]) {
        m_over[0] = ox;
        m_over[1] = oy;
        QQuickItem *content = m_target->property("contentItem").value<QQuickItem *>();
        if (content && !m_translate) { // a QML Translate on the Flickable's contentItem (public QML API)
            QQmlEngine *engine = qmlEngine(this) ? qmlEngine(this) : qmlEngine(m_target);
            if (engine) {
                QQmlComponent c(engine);
                c.setData("import QtQuick\nTranslate {}", QUrl());
                m_translate = c.create();
                if (m_translate) {
                    m_translate->setParent(content);
                    QQmlListReference(content, "transform").append(m_translate);
                }
            }
        }
        if (m_translate) {
            m_translate->setProperty("x", -ox);
            m_translate->setProperty("y", -oy);
        }
        const bool showing = ox != 0 || oy != 0; // clip only while the band shows, so nothing draws outside
        if (showing && !m_clipSet) { m_clipWas = m_target->clip(); m_target->setClip(true); m_clipSet = true; }
        else if (!showing && m_clipSet) { m_target->setClip(m_clipWas); m_clipSet = false; }
        Q_EMIT overshootChanged();
    }
}

static skeuoscroll::Input toInput(const QWheelEvent *e)
{
    skeuoscroll::Input in;
    switch (e->phase()) {
    case Qt::ScrollBegin: in.phase = skeuoscroll::Input::Begin; break;
    case Qt::ScrollUpdate: in.phase = skeuoscroll::Input::Update; break;
    case Qt::ScrollEnd: in.phase = skeuoscroll::Input::End; break;
    case Qt::ScrollMomentum: in.phase = skeuoscroll::Input::Momentum; break;
    default: break;
    }
    in.pixel = e->pixelDelta();
    in.angle = e->angleDelta();
    return in;
}

bool ScrollHandler::eventFilter(QObject *o, QEvent *e)
{
    if (o != m_target)
        return false;
    if (e->type() == QEvent::MouseButtonPress && (m_scroller.active() || m_scroller.tracking()))
        m_scroller.stop();
    if (e->type() != QEvent::Wheel)
        return false;
    auto *we = static_cast<QWheelEvent *>(e);
    if (we->modifiers() & (Qt::ControlModifier | Qt::ShiftModifier | Qt::AltModifier))
        return false;
    sync();
    const bool took = m_scroller.handle(toInput(we), m_clock.elapsed());
    if (m_scroller.needsGapTimer())
        m_gap.start(m_params.gapMs);
    if (took)
        we->accept();
    return took || we->phase() == Qt::ScrollBegin || we->phase() == Qt::ScrollEnd; // the Flickable never runs its own
}
