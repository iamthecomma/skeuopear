// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* R1F2 injector/recorder. Env:
   R1F2_TARGET  class name of the widget to aim at (KItemListContainer, Konsole::TerminalDisplay, QListView...)
                or "quick:<objectName or empty>" = the tallest Flickable in the first QQuickWindow
   R1F2_SCRIPT  ';'-separated steps: wait:<ms> | fling:<events>:<peak px>:<ms between> (touchpad, phases,
                negative px = content moves up = scroll down) | wheel:<notches>:<ms between>:<+1|-1>
   R1F2_START   ms after the first exposed window before the script starts (default 4000)
   R1F2_OUT     JSON written at the end; then the app quits (R1F2_KEEP=1: stays)
   Frame record: for widgets each Paint of the target's viewport, for Qt Quick each frameSwapped:
   [t ms, content top in window px, probe value]. CPU = getrusage self delta over the script. */
#include <QGenericPlugin>
#include <QGuiApplication>
#include <QApplication>
#include <QAbstractScrollArea>
#include <QScrollBar>
#include <QElapsedTimer>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QPointer>
#include <QQuickItem>
#include <QQuickWindow>
#include <QQuickWidget>
#include <QTimer>
#include <QWidget>
#include <QWindow>
#include <qpa/qwindowsysteminterface.h>
#include <sys/resource.h>

static double cpuMs()
{
    rusage r; getrusage(RUSAGE_SELF, &r);
    return (r.ru_utime.tv_sec + r.ru_stime.tv_sec) * 1000.0 + (r.ru_utime.tv_usec + r.ru_stime.tv_usec) / 1000.0;
}

class Injector : public QObject
{
public:
    Injector()
    {
        m_clock.start();
        m_poll.setInterval(200);
        connect(&m_poll, &QTimer::timeout, this, &Injector::findTarget);
        QTimer::singleShot(0, this, [this] { m_poll.start(); });
    }
    bool eventFilter(QObject *o, QEvent *e) override
    {
        if (e->type() == QEvent::Paint && o == m_paintOn)
            QTimer::singleShot(0, this, &Injector::record); // after the paint: what was just drawn
        return false;
    }

private:
    void findTarget()
    {
        const QByteArray want = qgetenv("R1F2_TARGET");
        if (want.startsWith("quick:")) {
            QList<QPair<QQuickWindow *, QWidget *>> wins; // exposed QQuickWindows, and QQuickWidgets' offscreen ones
            for (QWindow *w : QGuiApplication::topLevelWindows())
                if (auto qw = qobject_cast<QQuickWindow *>(w); qw && qw->isExposed()) wins.append({qw, nullptr});
            if (qApp->inherits("QApplication"))
                for (QWidget *w : QApplication::allWidgets())
                    if (auto qqw = qobject_cast<QQuickWidget *>(w); qqw && qqw->isVisible()) wins.append({qqw->quickWindow(), qqw});
            for (auto [qw, host] : wins) {
                {
                    QQuickItem *best = nullptr;
                    const QString name = QString::fromUtf8(want.mid(6));
                    QList<QQuickItem *> items, todo{qw->contentItem()}; // the visual tree (Kirigami pages have other QObject parents)
                    while (!todo.isEmpty()) { QQuickItem *x = todo.takeFirst(); items.append(x); todo.append(x->childItems()); }
                    for (QQuickItem *it : items) {
                        if (!it->inherits("QQuickFlickable") || !it->isVisible() || it->height() < 100) continue;
                        if (!name.isEmpty() && it->objectName() != name) continue;
                        if (it->property("contentHeight").toReal() <= it->height() + 50) continue;
                        if (!best || it->width() * it->height() > best->width() * best->height()) best = it;
                    }
                    if (best && (!m_quick || best->height() > m_quick->height())) {
                        m_quick = best; m_cont = best->property("contentItem").value<QQuickItem *>();
                        m_host = host; m_window = host ? host->window()->windowHandle() : qw; m_qwin = qw;
                    }
                }
            }
            if (!m_quick) return;
            if (!m_window) return;
            if (m_host) { m_paintOn = m_host; m_host->installEventFilter(this); } // a QQuickWidget shows on its own Paint
            else connect(m_qwin.data(), &QQuickWindow::frameSwapped, this, &Injector::record, Qt::DirectConnection);
            const QPointF c = m_quick->mapToScene(QPointF(m_quick->width() / 2, m_quick->height() / 2));
            m_point = m_host ? QPointF(m_host->mapTo(m_host->window(), c.toPoint())) : c;
        } else {
            QWidget *t = nullptr;
            for (QWidget *w : QApplication::allWidgets())
                if (w->inherits(want.constData()) && w->isVisible() && w->window()->windowHandle() && w->window()->windowHandle()->isExposed())
                    t = w;
            if (!t) return;
            m_target = t;
            m_window = t->window()->windowHandle();
            auto area = qobject_cast<QAbstractScrollArea *>(t);
            m_paintOn = area ? area->viewport() : t;
            while (auto inner = qobject_cast<QAbstractScrollArea *>(m_paintOn.data())) m_paintOn = inner->viewport();
            m_paintOn->installEventFilter(this);
            m_bar = area ? area->verticalScrollBar() : t->findChild<QScrollBar *>();
            m_point = t->mapTo(t->window(), QPointF(t->width() / 2, t->height() / 2));
        }
        m_poll.stop();
        qWarning("r1f2inject: target %s in window %p at %.0f,%.0f", qgetenv("R1F2_TARGET").constData(), (void *)m_window.data(), m_point.x(), m_point.y());
        const int start = qEnvironmentVariableIsSet("R1F2_START") ? qEnvironmentVariableIntValue("R1F2_START") : 4000;
        QTimer::singleShot(start, this, &Injector::begin);
    }
    double contentTop() const
    {
        if (m_quick && m_cont) return m_cont->mapToScene(QPointF(0, 0)).y();
        if (!m_target) return 0;
        auto area = qobject_cast<QAbstractScrollArea *>(m_target.data());
        if (!area) return -(m_bar ? m_bar->value() : 0);
        return area->viewport()->mapTo(m_target->window(), QPoint(0, 0)).y() - area->verticalScrollBar()->value();
    }
    double probe() const
    {
        if (m_quick) return m_quick->property("contentY").toReal();
        return m_bar ? m_bar->value() : 0;
    }
    void record()
    {
        if (!m_running) return;
        m_frames.append(QJsonArray{double(m_clock.nsecsElapsed()) / 1e6 - m_t0, contentTop(), probe()});
    }
    void begin()
    {
        qWarning("r1f2inject: script starts");
        m_steps = QString::fromUtf8(qgetenv("R1F2_SCRIPT")).split(u';', Qt::SkipEmptyParts);
        m_t0 = double(m_clock.nsecsElapsed()) / 1e6;
        m_cpu0 = cpuMs();
        m_running = true;
        record();
        next();
    }
    void send(QPoint pix, QPoint ang, Qt::ScrollPhase ph)
    {
        if (!m_window) return;
        const QPointF g = m_window->mapToGlobal(m_point);
        QWindowSystemInterface::handleWheelEvent(m_window, ulong(m_clock.elapsed()), m_point, g, pix, ang, Qt::NoModifier, ph,
                                                 Qt::MouseEventNotSynthesized, false);
        m_events.append(QJsonArray{double(m_clock.nsecsElapsed()) / 1e6 - m_t0, int(ph), pix.y(), ang.y()});
    }
    void next()
    {
        if (m_steps.isEmpty()) { finish(); return; }
        const QStringList a = m_steps.takeFirst().split(u':');
        if (a[0] == u"wait") { QTimer::singleShot(a.value(1).toInt(), this, &Injector::next); return; }
        if (a[0] == u"fling") {
            const int n = a.value(1).toInt(), every = a.value(3, QStringLiteral("8")).toInt();
            const double peak = a.value(2).toDouble();
            send({}, {}, Qt::ScrollBegin);
            for (int i = 1; i <= n; ++i) {
                // ramp up over the first third, hold, ease a little at the very end (a real flick)
                const double f = i <= n / 3 ? double(i) / (n / 3 + 1) : (i == n ? 0.8 : 1.0);
                const int px = qRound(peak * f);
                QTimer::singleShot(every * i, this, [this, px] { send({0, px}, {0, px * 12}, Qt::ScrollUpdate); });
            }
            QTimer::singleShot(every * n + 6, this, [this] { send({}, {}, Qt::ScrollEnd); next(); });
            return;
        }
        if (a[0] == u"wheel") {
            const int n = a.value(1).toInt(), every = a.value(2).toInt(), dir = a.value(3, QStringLiteral("-1")).toInt();
            for (int i = 0; i < n; ++i)
                QTimer::singleShot(every * i, this, [this, dir] { send({}, {0, 120 * dir}, Qt::NoScrollPhase); });
            QTimer::singleShot(every * n, this, &Injector::next);
            return;
        }
        next();
    }
    void finish()
    {
        m_running = false;
        qWarning("r1f2inject: done, %d frames", int(m_frames.size()));
        QJsonObject o{{"target", QString::fromUtf8(qgetenv("R1F2_TARGET"))}, {"style", QString::fromUtf8(qgetenv("QT_STYLE_OVERRIDE"))},
                      {"platform", QGuiApplication::platformName()}, {"script", QString::fromUtf8(qgetenv("R1F2_SCRIPT"))},
                      {"wall_ms", double(m_clock.nsecsElapsed()) / 1e6 - m_t0}, {"cpu_ms", cpuMs() - m_cpu0},
                      {"frames", m_frames}, {"events", m_events},
                      {"view_h", m_quick ? m_quick->height() : (m_paintOn ? m_paintOn->height() : 0)},
                      {"refresh_hz", m_window && m_window->screen() ? m_window->screen()->refreshRate() : 0}};
        QFile f(QString::fromLocal8Bit(qgetenv("R1F2_OUT")));
        if (f.open(QIODevice::WriteOnly)) f.write(QJsonDocument(o).toJson(QJsonDocument::Compact));
        f.close();
        if (!qEnvironmentVariableIntValue("R1F2_KEEP")) QTimer::singleShot(300, qApp, &QCoreApplication::quit);
    }
    QElapsedTimer m_clock;
    QTimer m_poll;
    QPointer<QWidget> m_target, m_paintOn;
    QPointer<QScrollBar> m_bar;
    QPointer<QQuickItem> m_quick, m_cont;
    QPointer<QWindow> m_window;
    QPointer<QQuickWindow> m_qwin;
    QPointer<QWidget> m_host;
    QPointF m_point;
    QStringList m_steps;
    QJsonArray m_frames, m_events;
    double m_t0 = 0, m_cpu0 = 0;
    bool m_running = false;
};

class R1F2InjectPlugin : public QGenericPlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QGenericPluginFactoryInterface_iid FILE "inject.json")
public:
    QObject *create(const QString &, const QString &) override { qWarning("r1f2inject: loaded in %s", qPrintable(QCoreApplication::applicationName())); return new Injector; }
};
#include "inject.moc"
