// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
#include "skeuopearscroll.h"

#include <KConfigGroup>
#include <KSharedConfig>

#include <QAbstractItemView>
#include <QAbstractScrollArea>
#include <QApplication>
#include <QLoggingCategory>
#include <QPlainTextEdit>
#include <QScrollBar>
#include <QScrollEvent>
#include <QTimer>
#include <QWheelEvent>
#include <QWidget>
#include <QWindow>

#include <cmath>
#include <functional>

Q_LOGGING_CATEGORY(SKEUOPEAR_SCROLL, "skeuopear.scroll", QtWarningMsg)

namespace Skeuopear
{

/* one display-frame clock per scrolling view: QWindow::requestUpdate (Wayland: paced by frame callbacks),
   UpdateRequest seen by a filter on that window; a 16 ms timer when the view has no window yet */
class FrameClock : public QObject, public skeuoscroll::Clock
{
public:
    FrameClock(QWidget *view, std::function<void(double)> tick)
        : m_view(view)
        , m_tick(std::move(tick))
    {
        m_timer.setSingleShot(true);
        m_timer.setInterval(16);
        connect(&m_timer, &QTimer::timeout, this, [this] { fire(); });
    }
    void request() override
    {
        if (m_pending)
            return;
        m_pending = true;
        if (!m_running) { // a motion starts: the first step is one frame long
            m_running = true;
            m_last.start();
            m_lastMs = -16;
        }
        QWindow *w = m_view ? m_view->window()->windowHandle() : nullptr;
        if (w && w->isExposed()) {
            if (w != m_window) {
                if (m_window)
                    m_window->removeEventFilter(this);
                m_window = w;
                w->installEventFilter(this);
            }
            w->requestUpdate();
        } else {
            m_timer.start(); // hidden/unexposed: keep stepping slowly so the motion still ends
        }
    }
    void idle() { m_running = false; m_pending = false; }
    bool eventFilter(QObject *o, QEvent *e) override
    {
        if (o == m_window && e->type() == QEvent::UpdateRequest && m_pending)
            fire(); // never eat it: the widget repaint rides on the same request
        return false;
    }
    ~FrameClock() override
    {
        if (m_window)
            m_window->removeEventFilter(this);
    }

private:
    void fire()
    {
        m_pending = false;
        const qint64 now = m_last.elapsed();
        const double dt = (now - m_lastMs) / 1000.0;
        m_lastMs = now;
        m_tick(dt);
        if (!m_pending)
            m_running = false;
    }
    QPointer<QWidget> m_view;
    QPointer<QWindow> m_window;
    std::function<void(double)> m_tick;
    QTimer m_timer;
    QElapsedTimer m_last;
    qint64 m_lastMs = 0;
    bool m_pending = false, m_running = false;
};

struct ScrollManager::Area {
    QPointer<QAbstractScrollArea> area;
    QPointer<QWidget> filtered;
    skeuoscroll::Scroller scroller;
    FrameClock *clock = nullptr;
    QTimer *gap = nullptr;
    double lastSet[2] = {0, 0};
    bool dolphin = false;
    // an item view's own scroll modes before we forced ScrollPerPixel: put back on unpolish (style change).
    // followedStyle: the mode was the style's hint (taken as never set by the app) → reset, so the next style's hint applies
    bool modesForced = false;
    QAbstractItemView::ScrollMode oldMode[2] = {QAbstractItemView::ScrollPerItem, QAbstractItemView::ScrollPerItem};
    bool followedStyle[2] = {false, false};
    explicit Area(const skeuoscroll::Params *p)
        : scroller(p)
    {
    }
    ~Area() // owns its clock and gap timer (also when the manager goes with the style: no stray tick on freed data)
    {
        delete clock;
        delete gap;
    }
};

struct ScrollManager::Line {
    QPointer<QWidget> view; // the widget that gets the wheel (Konsole::TerminalDisplay, QPlainTextEdit)
    QPointer<QWidget> filtered;
    QPointer<QScrollBar> bar;
    skeuoscroll::VelocityTracker vt;
    FrameClock *clock = nullptr;
    QTimer *gap = nullptr;
    bool tracking = false, coasting = false, sending = false;
    int startValue = 0, lastValue = 0;
    ~Line()
    {
        delete clock;
        delete gap;
    }
    double sumPixel = 0, sumAngle = 0, ratio = 1, v = 0, carry = 0, sinceMove = 0;
    QPointF pos, globalPos;
};

ScrollManager::ScrollManager(QObject *parent)
    : QObject(parent)
{
    m_clock.start();
    readConfig();
    m_globalsWatcher = KConfigWatcher::create(KSharedConfig::openConfig());
    m_ownWatcher = KConfigWatcher::create(KSharedConfig::openConfig(QStringLiteral("skeuopearrc")));
    connect(m_globalsWatcher.data(), &KConfigWatcher::configChanged, this, &ScrollManager::readConfig);
    connect(m_ownWatcher.data(), &KConfigWatcher::configChanged, this, &ScrollManager::readConfig);
}

ScrollManager::~ScrollManager()
{
    for (QObject *f : m_areas.keys() + m_lines.keys())
        f->removeEventFilter(this);
    qDeleteAll(m_areas);
    qDeleteAll(m_lines);
}

/* Momentum/Bounce: personal switches (skeuopearrc [Scrolling], cascades from /etc/xdg); SmoothScroll: the
   kdeglobals key Kirigami reads too. Physics constants stay in skeuoscroll::Params (tokens). */
void ScrollManager::readConfig()
{
    KSharedConfig::openConfig()->reparseConfiguration();
    auto own = KSharedConfig::openConfig(QStringLiteral("skeuopearrc"));
    own->reparseConfiguration();
    const KConfigGroup s(own, QStringLiteral("Scrolling"));
    m_params.momentum = s.readEntry("Momentum", true);
    m_params.bounce = m_params.momentum && s.readEntry("Bounce", true);
    m_params.smoothWheel = KConfigGroup(KSharedConfig::openConfig(), QStringLiteral("KDE")).readEntry("SmoothScroll", true);
}

void ScrollManager::registerWidget(QWidget *w)
{
    if (!w || (w->window()->windowType() & Qt::WindowType_Mask) == Qt::Popup)
        return;
    if (w->inherits("Konsole::TerminalDisplay")) {
        if (auto bar = w->findChild<QScrollBar *>())
            addLine(w, w, bar);
        return;
    }
    auto area = qobject_cast<QAbstractScrollArea *>(w);
    if (!area || area->inherits("QComboBoxListView"))
        return;
    if (auto pte = qobject_cast<QPlainTextEdit *>(area)) {
        addLine(pte, pte->viewport(), pte->verticalScrollBar());
        return;
    }
    // an area that is another area's viewport (Dolphin's inner QGraphicsView) belongs to that outer area
    if (auto outer = qobject_cast<QAbstractScrollArea *>(area->parentWidget()); outer && outer->viewport() == area)
        return;
    addArea(area);
}

void ScrollManager::unregisterWidget(QWidget *w)
{
    for (auto it = m_areas.begin(); it != m_areas.end(); ++it)
        if (it.value()->area == w) {
            Area *a = it.value();
            if (auto iv = qobject_cast<QAbstractItemView *>(w); iv && a->modesForced) { // unpolish only, not on destroy
                // RVH: an axis the app changed after we forced it is the app's own now: left alone. setXScrollMode() marks
                // the mode as the app's (Qt then ignores later style hints), so a mode that was only the style's hint is
                // reset instead of set: Qt's StyleChange re-reads the next style's hint.
                if (iv->horizontalScrollMode() == QAbstractItemView::ScrollPerPixel) {
                    if (a->followedStyle[0])
                        iv->resetHorizontalScrollMode();
                    else
                        iv->setHorizontalScrollMode(a->oldMode[0]);
                }
                if (iv->verticalScrollMode() == QAbstractItemView::ScrollPerPixel) {
                    if (a->followedStyle[1])
                        iv->resetVerticalScrollMode();
                    else
                        iv->setVerticalScrollMode(a->oldMode[1]);
                }
            }
            forget(it.key());
            return;
        }
    for (auto it = m_lines.begin(); it != m_lines.end(); ++it)
        if (it.value()->view == w) {
            forget(it.key());
            return;
        }
}

void ScrollManager::forget(QObject *f)
{
    if (Area *a = m_areas.take(f)) {
        f->removeEventFilter(this);
        delete a;
    }
    if (Line *l = m_lines.take(f)) {
        f->removeEventFilter(this);
        delete l;
    }
}

void ScrollManager::addArea(QAbstractScrollArea *area)
{
    // the wheel arrives at the innermost viewport (Dolphin: the QGraphicsView's own viewport)
    QWidget *inner = area->viewport();
    while (auto sub = qobject_cast<QAbstractScrollArea *>(inner))
        inner = sub->viewport();
    if (!inner || m_areas.contains(inner))
        return;
    Area *a = new Area(&m_params);
    if (auto iv = qobject_cast<QAbstractItemView *>(area)) { // the maths moves pixels; row steps cannot glide
        a->modesForced = true;
        a->oldMode[0] = iv->horizontalScrollMode();
        a->oldMode[1] = iv->verticalScrollMode();
        const auto hint = QAbstractItemView::ScrollMode(iv->style()->styleHint(QStyle::SH_ItemView_ScrollMode, nullptr, iv));
        a->followedStyle[0] = a->oldMode[0] == hint;
        a->followedStyle[1] = a->oldMode[1] == hint;
        iv->setVerticalScrollMode(QAbstractItemView::ScrollPerPixel);
        iv->setHorizontalScrollMode(QAbstractItemView::ScrollPerPixel);
    }
    a->area = area;
    a->filtered = inner;
    a->dolphin = area->inherits("KItemListContainer");
    a->clock = new FrameClock(area, [this, a](double dt) { syncArea(a); a->scroller.tick(dt); });
    a->scroller.setClock(a->clock);
    a->scroller.onApply = [this, a] { applyArea(a); };
    a->gap = new QTimer;
    a->gap->setSingleShot(true);
    connect(a->gap, &QTimer::timeout, this, [this, a] { a->scroller.gapTimeout(m_clock.elapsed()); });
    m_areas.insert(inner, a);
    inner->installEventFilter(this);
    connect(inner, &QObject::destroyed, this, [this, inner] { forget(inner); });
    qCDebug(SKEUOPEAR_SCROLL) << "area" << area->metaObject()->className() << "filter on" << inner->metaObject()->className();
}

void ScrollManager::addLine(QWidget *view, QWidget *filterOn, QScrollBar *bar)
{
    if (m_lines.contains(filterOn))
        return;
    Line *l = new Line;
    l->view = view;
    l->filtered = filterOn;
    l->bar = bar;
    l->clock = new FrameClock(view, [this, l](double dt) { lineTick(l, dt); });
    l->gap = new QTimer;
    l->gap->setSingleShot(true);
    l->gap->setInterval(m_params.gapMs);
    connect(l->gap, &QTimer::timeout, this, [this, l] {
        QWheelEvent end(l->pos, l->globalPos, {}, {}, Qt::NoButton, Qt::NoModifier, Qt::ScrollEnd, false);
        lineWheel(l, &end);
    });
    m_lines.insert(filterOn, l);
    filterOn->installEventFilter(this);
    connect(filterOn, &QObject::destroyed, this, [this, filterOn] { forget(filterOn); });
    qCDebug(SKEUOPEAR_SCROLL) << "line view" << view->metaObject()->className();
}

/* bounds from the bars; a bar value we did not set = someone else moved it (keys, bar drag, the app) */
void ScrollManager::syncArea(Area *a)
{
    if (!a->area)
        return;
    QScrollBar *bars[2] = {a->area->horizontalScrollBar(), a->area->verticalScrollBar()};
    const QSize vs = a->area->viewport()->size();
    const double view[2] = {double(vs.width()), double(vs.height())};
    for (int i = 0; i < 2; ++i) {
        skeuoscroll::Axis &x = a->scroller.axis(i);
        x.setBounds(bars[i]->minimum(), bars[i]->maximum(), view[i]);
        if (x.mode() == skeuoscroll::Axis::Idle)
            x.syncExternal(bars[i]->value());
        else if (std::abs(bars[i]->value() - a->lastSet[i]) > 0.6)
            x.syncExternal(bars[i]->value());
        /* speed match: content px per touchpad px of the app's own scrolling (Dolphin: its step already holds
           the lines), and a wheel notch = the app's own notch */
        double steps = bars[i]->singleStep();
        if (!a->dolphin)
            steps *= QApplication::wheelScrollLines();
        a->scroller.setGain(i, qBound(1.0, steps / 10.0, 8.0));
        a->scroller.setNotch(i, qMax(1, qMin(bars[i]->singleStep() * QApplication::wheelScrollLines(), bars[i]->pageStep())));
    }
}

void ScrollManager::applyArea(Area *a)
{
    if (!a->area)
        return;
    const skeuoscroll::Axis &x = a->scroller.axis(0), &y = a->scroller.axis(1);
    const QPointF pos(std::round(x.position()), std::round(y.position()));
    const QPointF over(std::round(x.overshoot()), std::round(y.overshoot()));
    a->lastSet[0] = pos.x();
    a->lastSet[1] = pos.y();
    QScrollEvent ev(pos, over, QScrollEvent::ScrollUpdated);
    QCoreApplication::sendEvent(a->area, &ev);
}

static skeuoscroll::Input toInput(const QWheelEvent *e)
{
    skeuoscroll::Input in;
    switch (e->phase()) {
    case Qt::ScrollBegin: in.phase = skeuoscroll::Input::Begin; break;
    case Qt::ScrollUpdate: in.phase = skeuoscroll::Input::Update; break;
    case Qt::ScrollEnd: in.phase = skeuoscroll::Input::End; break;
    case Qt::ScrollMomentum: in.phase = skeuoscroll::Input::Momentum; break;
    default: in.phase = skeuoscroll::Input::NoPhase; break;
    }
    in.pixel = e->pixelDelta();
    in.angle = e->angleDelta();
    if (e->inverted()) { // natural scrolling arrives already inverted in the deltas
    }
    return in;
}

bool ScrollManager::areaWheel(Area *a, QWheelEvent *e)
{
    if (!m_params.momentum && e->phase() == Qt::NoScrollPhase && e->pixelDelta().isNull() && !m_params.smoothWheel)
        return false;
    if (e->modifiers() & (Qt::ControlModifier | Qt::ShiftModifier | Qt::AltModifier))
        return false; // zoom / page / horizontal: the app's own meaning
    syncArea(a);
    const bool took = a->scroller.handle(toInput(e), m_clock.elapsed());
    if (a->scroller.needsGapTimer())
        a->gap->start(m_params.gapMs);
    if (took)
        e->accept();
    return took;
}

/* Konsole / QPlainTextEdit: the real events go through untouched; we only measure. At lift-off, if the
   gesture moved the scroll bar (so the app scrolls its history, not a mouse-reporting TUI), coast with
   synthetic ScrollMomentum events whose angle/pixel ratio is the one the real events had. */
bool ScrollManager::lineWheel(Line *l, QWheelEvent *e)
{
    if (l->sending || !l->bar || !m_params.momentum)
        return false;
    const qint64 now = m_clock.elapsed();
    const bool touch = e->phase() != Qt::NoScrollPhase || !e->pixelDelta().isNull();
    if (!touch || e->phase() == Qt::ScrollMomentum)
        return l->coasting && e->phase() == Qt::ScrollMomentum; // the platform's inertia: ours replaces it
    if (e->phase() == Qt::ScrollBegin || (!l->tracking && e->phase() != Qt::ScrollEnd)) {
        l->tracking = true;
        l->coasting = false;
        l->clock->idle();
        l->vt.reset();
        l->startValue = l->bar->value();
        l->sumPixel = l->sumAngle = 0;
    }
    l->pos = e->position();
    l->globalPos = e->globalPosition();
    if (e->phase() == Qt::ScrollEnd) {
        if (!l->tracking)
            return false;
        l->tracking = false;
        l->gap->stop();
        const double v = l->vt.velocity(now).y();
        const bool moved = l->bar->value() != l->startValue;
        if (moved && std::abs(v) >= m_params.minFling && l->sumPixel != 0) {
            l->ratio = l->sumAngle / l->sumPixel;
            l->v = v;
            l->carry = 0;
            l->sinceMove = 0;
            l->lastValue = l->bar->value();
            l->coasting = true;
            l->clock->request();
        }
        return false;
    }
    const double py = e->pixelDelta().isNull() ? e->angleDelta().y() / 12.0 : e->pixelDelta().y();
    l->vt.add(now, 0, py);
    l->sumPixel += py;
    l->sumAngle += e->angleDelta().y();
    if (e->phase() == Qt::NoScrollPhase)
        l->gap->start();
    return false;
}

void ScrollManager::lineTick(Line *l, double dt)
{
    if (!l->coasting || !l->view || !l->bar)
        return;
    dt = qBound(0.0, dt, 0.05);
    const double lam = -std::log(m_params.decel) * 1000.0;
    const double e = std::exp(-lam * dt);
    l->carry += l->v / lam * (1.0 - e);
    l->v *= e;
    const int px = int(l->carry); // whole pixels only; the app rounds to lines itself
    if (px != 0) {
        l->carry -= px;
        const QPoint pix(0, px), ang(0, int(std::round(px * l->ratio)));
        QWheelEvent ev(l->pos, l->globalPos, pix, ang, Qt::NoButton, Qt::NoModifier, Qt::ScrollMomentum, false);
        l->sending = true;
        QCoreApplication::sendEvent(l->view, &ev);
        l->sending = false;
        const int value = l->bar ? l->bar->value() : l->lastValue;
        if (value != l->lastValue) {
            l->lastValue = value;
            l->sinceMove = 0;
        } else {
            l->sinceMove += std::abs(ang.y());
        }
    }
    const bool atEnd = l->bar && ((l->v > 0 && l->bar->value() <= l->bar->minimum()) || (l->v < 0 && l->bar->value() >= l->bar->maximum()));
    // stop: slow, at an end of the history, or two notches sent without the bar moving (a TUI took them)
    if (std::abs(l->v) < m_params.stopSpeed || atEnd || l->sinceMove >= 240) {
        l->coasting = false;
        return;
    }
    l->clock->request();
}

bool ScrollManager::eventFilter(QObject *o, QEvent *e)
{
    switch (e->type()) {
    case QEvent::Wheel:
        if (Area *a = m_areas.value(o))
            return areaWheel(a, static_cast<QWheelEvent *>(e));
        if (Line *l = m_lines.value(o))
            return lineWheel(l, static_cast<QWheelEvent *>(e));
        break;
    case QEvent::MouseButtonPress:
        if (Area *a = m_areas.value(o); a && (a->scroller.active() || a->scroller.tracking()))
            a->scroller.stop(); // a click stops a coast where it is
        if (Line *l = m_lines.value(o))
            l->coasting = false;
        break;
    case QEvent::Hide:
        if (Area *a = m_areas.value(o); a && a->scroller.active())
            a->scroller.stop();
        if (Line *l = m_lines.value(o))
            l->coasting = false;
        break;
    default:
        break;
    }
    return false;
}

} // namespace Skeuopear
