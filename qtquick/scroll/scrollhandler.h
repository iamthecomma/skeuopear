// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* ScrollHandler { target: <Flickable> }: filters its own Flickable's wheel events (no tree walk, no app-wide
   filter), keeps contentX/Y inside the Flickable's bounds and shows the rubber band as a Translate on the
   Flickable's contentItem (no margins touched, so no ListView fixup snap and Kirigami's ScrollablePage
   contentHeight<->margin binding stays as it is). Clock = the window's afterAnimating + update(). */
#pragma once
#include "skeuoscroll.h"
#include <QElapsedTimer>
#include <QObject>
#include <QPointer>
#include <QQuickItem>
#include <QTimer>
#include <QtQml/qqmlregistration.h>

class QQuickWindow;

class ScrollHandler : public QObject, public skeuoscroll::Clock
{
    Q_OBJECT
    QML_ELEMENT
    Q_PROPERTY(QQuickItem *target READ target WRITE setTarget NOTIFY targetChanged)
    Q_PROPERTY(qreal overshootX READ overshootX NOTIFY overshootChanged)
    Q_PROPERTY(qreal overshootY READ overshootY NOTIFY overshootChanged)
    Q_PROPERTY(bool active READ isActive NOTIFY overshootChanged)
public:
    explicit ScrollHandler(QObject *parent = nullptr);
    QQuickItem *target() const { return m_target; }
    void setTarget(QQuickItem *t);
    qreal overshootX() const { return m_over[0]; }
    qreal overshootY() const { return m_over[1]; }
    bool isActive() const { return m_scroller.active() || m_scroller.tracking(); }
    void request() override;
    bool eventFilter(QObject *o, QEvent *e) override;
Q_SIGNALS:
    void targetChanged();
    void overshootChanged();
    void wheel(QObject *wheel); // apps may look; accepted state not yet re-provided (prototype)
private:
    void sync();
    void apply();
    void frame();
    void attachWindow();
    skeuoscroll::Params m_params;
    skeuoscroll::Scroller m_scroller;
    QPointer<QQuickItem> m_target;
    QPointer<QQuickWindow> m_window;
    QPointer<QObject> m_translate;
    QElapsedTimer m_clock;
    QTimer m_gap;
    qint64 m_lastFrame = -1;
    double m_lastSet[2] = {0, 0};
    qreal m_over[2] = {0, 0};
    bool m_pending = false, m_clipWas = false, m_clipSet = false;
};
