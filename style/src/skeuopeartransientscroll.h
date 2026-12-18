// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* Transient scroll bars (SC1/decidido.4, STYLE1 2026-12-18): a bar shows while its view scrolls, while the pointer is over
   it or while it is dragged, then fades out (10.8 "Show scroll bars: when scrolling"). Qt's own transient support
   (SH_ScrollBar_Transient) lays the bars over the contents and flashes them for one event-loop turn (State_On); this
   keeps them up for HoldMs and fades them over FadeMs. Every QScrollBar also flashes on valueChanged, so bars Qt does not
   flash itself (Konsole's terminal, line views scrolled by the app) behave the same. Qt Quick bars (no widget) are
   drawn as before. */
#pragma once

#include <QElapsedTimer>
#include <QHash>
#include <QObject>
#include <QPointer>

class QScrollBar;
class QTimer;
class QWidget;

namespace Skeuopear
{

class TransientScrollBars : public QObject
{
    Q_OBJECT

public:
    explicit TransientScrollBars(QObject *parent = nullptr);

    static constexpr int HoldMs = 800;
    static constexpr int FadeMs = 250;

    //* flash the bar whenever its value changes
    void registerScrollBar(QScrollBar *);
    void unregisterScrollBar(QScrollBar *);

    //* opacity to draw the bar with; `active` (flashed, hovered, pressed) shows it fully and restarts the hold
    qreal opacity(const QWidget *, bool active);

private:
    void flash(QWidget *);
    void tick();

    struct Entry {
        QPointer<QWidget> widget;
        qint64 lastActive = -1;
    };
    QHash<const QObject *, Entry> _entries;
    QElapsedTimer _clock;
    QTimer *_timer = nullptr;
};

} // namespace Skeuopear
