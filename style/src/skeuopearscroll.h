// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* Skeuopear scrolling, Qt Widgets front-end of the shared core (scroll/src/skeuoscroll.h; R1F spec §2).
   - Pixel views (every QAbstractScrollArea except line-based ones): the core owns the position; applied through
     Qt's public QScrollEvent (contentPos + overshootDistance), which sets the bars and moves the viewport.
   - Line views (Konsole's TerminalDisplay, QPlainTextEdit): the app keeps its own line scrolling; after the
     fingers lift we send decaying ScrollMomentum wheel events, stopped when the view's scroll bar stops moving.
   Filters are per viewport, installed at polish time (no app-wide filter). Frame clock = QWindow::requestUpdate. */
#pragma once

#include "skeuoscroll.h"

#include <KConfigWatcher>
#include <QElapsedTimer>
#include <QHash>
#include <QObject>
#include <QPointer>

class QAbstractScrollArea;
class QScrollBar;
class QTimer;
class QWheelEvent;
class QWidget;
class QWindow;

namespace Skeuopear
{

class FrameClock;

class ScrollManager : public QObject
{
    Q_OBJECT
public:
    explicit ScrollManager(QObject *parent = nullptr);
    ~ScrollManager() override;
    void registerWidget(QWidget *widget);
    void unregisterWidget(QWidget *widget);
    bool eventFilter(QObject *object, QEvent *event) override;

private:
    struct Area;
    struct Line;
    void readConfig();
    void addArea(QAbstractScrollArea *area);
    void addLine(QWidget *view, QWidget *filterOn, QScrollBar *bar);
    void syncArea(Area *a);
    void applyArea(Area *a);
    bool areaWheel(Area *a, QWheelEvent *e);
    bool lineWheel(Line *l, QWheelEvent *e);
    void lineTick(Line *l, double dt);
    void forget(QObject *filtered);

    skeuoscroll::Params m_params;
    KConfigWatcher::Ptr m_globalsWatcher, m_ownWatcher;
    QElapsedTimer m_clock;
    QHash<QObject *, Area *> m_areas; // filtered viewport -> area
    QHash<QObject *, Line *> m_lines; // filtered widget -> line view
};

} // namespace Skeuopear
