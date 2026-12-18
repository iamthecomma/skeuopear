// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
#include "skeuopeartransientscroll.h"

#include <QScrollBar>
#include <QTimer>

namespace Skeuopear
{

TransientScrollBars::TransientScrollBars(QObject *parent)
    : QObject(parent)
    , _timer(new QTimer(this))
{
    _clock.start();
    _timer->setInterval(16);
    connect(_timer, &QTimer::timeout, this, &TransientScrollBars::tick);
}

void TransientScrollBars::registerScrollBar(QScrollBar *bar)
{
    if (!bar || _entries.contains(bar)) {
        return;
    }
    _entries.insert(bar, Entry{bar, -1});
    connect(bar, &QAbstractSlider::valueChanged, this, [this, bar]() {
        flash(bar);
    });
    connect(bar, &QObject::destroyed, this, [this](QObject *object) {
        _entries.remove(object);
    });
}

void TransientScrollBars::unregisterScrollBar(QScrollBar *bar)
{
    if (!bar) {
        return;
    }
    _entries.remove(bar);
    disconnect(bar, nullptr, this, nullptr);
}

void TransientScrollBars::flash(QWidget *widget)
{
    auto it = _entries.find(widget);
    if (it == _entries.end()) {
        return;
    }
    it->lastActive = _clock.elapsed();
    widget->update();
    if (!_timer->isActive()) {
        _timer->start();
    }
}

qreal TransientScrollBars::opacity(const QWidget *widget, bool active)
{
    auto it = _entries.find(widget);
    if (it == _entries.end()) {
        return 1.0; // not one of ours (no QScrollBar): drawn as always
    }
    const qint64 now = _clock.elapsed();
    if (active) {
        it->lastActive = now;
        if (!_timer->isActive()) {
            _timer->start();
        }
        return 1.0;
    }
    if (it->lastActive < 0) {
        return 0.0;
    }
    const qint64 age = now - it->lastActive;
    if (age <= HoldMs) {
        return 1.0;
    }
    if (age >= HoldMs + FadeMs) {
        return 0.0;
    }
    const qreal t = qreal(age - HoldMs) / FadeMs;
    return 1.0 - t * t * (3.0 - 2.0 * t); // smoothstep fade
}

void TransientScrollBars::tick()
{
    // repaint bars that are fading (and the frame right after they reach 0); stop when none is left
    const qint64 now = _clock.elapsed();
    bool busy = false;
    for (auto it = _entries.begin(); it != _entries.end(); ++it) {
        if (it->lastActive < 0 || !it->widget) {
            continue;
        }
        const qint64 age = now - it->lastActive;
        if (age > HoldMs + FadeMs + 32) {
            continue;
        }
        busy = true;
        if (age >= HoldMs && it->widget->isVisible()) {
            it->widget->update();
        }
    }
    if (!busy) {
        _timer->stop();
    }
}

} // namespace Skeuopear
