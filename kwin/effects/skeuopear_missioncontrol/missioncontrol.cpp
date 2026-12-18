/*
    Skeuopear Mission Control gesture — C++ KWin effect (MC1 2026-12-18)
    SPDX-FileCopyrightText: 2026 Skeuopear contributors
    SPDX-License-Identifier: GPL-3.0-or-later

    The user: "there is a delay in the animation, and i cannot control it midway. its on or off. id like to see the speed
    attached to my movement, as apple does". TP2's KWin script fired KWin's "Cycle Overview" shortcut when the fingers
    lifted, so the whole 300 ms Overview animation played after the swipe.

    KWin's Overview effect follows the fingers on its own 4-finger swipe: three EffectTogglableState objects (desktop ->
    Overview, Overview -> Grid, desktop -> Grid) take a partial activation factor from the gesture and its QML draws that
    factor. Those state objects are public libkwin API (KWIN_EXPORT, effect/effecttogglablestate.h) and children of the
    Overview effect, so this effect registers 3-finger touchpad swipes up/down and drives the SAME states: no patch to KWin.
      up   on the desktop        -> desktop -> Overview, 1:1 with the fingers (KWin's 200-unit swipe = fully open)
      up   in the Overview       -> nothing, as on the Mac (MC1: TP2 went on to KWin's Grid; in his recorded STEP 3 one
                                    short flick then left every later up/down pair bouncing Grid <-> Overview, never
                                    back to the desktop). KWin's 4-finger up still goes on to the Grid.
      down in the Grid           -> Grid -> Overview (Grid opened by KWin's gesture or Meta+G)
      down in the Overview       -> Overview -> desktop, 1:1
      down on the desktop        -> nothing (the Mac's App Exposé is off by default; KWin's 4-finger down = Grid stays)
    Fingers back past where they started: the picture goes back to where it was (KWin then reports the other direction).
    Release (MC2, the user's video-scrub rule, common/skeuopear_flick.h, shared with Spaces and the pinch): a FAST move
    (>= 1.5 swipe-lengths/s over the last 80 ms) goes the way the fingers moved (on to the end, or back when flicked
    back); a SLOW one is decided by where the fingers left it (>= 0.5 goes on, else springs back). MC1 had
    progress + speed x 0.15 s >= 0.5. The settle itself is the Overview's own animation (its QML, OutCubic over its animationDuration)
    from wherever the fingers left it.
    Steps aside: skeuopearrc [Gestures] MissionControlFingers != 3 (common/skeuopear_gestures.h), desktops in more than
    one row (KWin's own 3-finger up/down then switch rows), another full-screen effect, a locked screen, Overview effect
    not loaded. Every 3-finger direction stays unambiguous: KWin's recogniser locks the axis (sideways = Spaces, SPACES2).

    Test seam (SKEUOPEAR_MC_TEST=1): /SkeuopearMissionControl on KWin's D-Bus connection: replay(file) feeds a recorded
    libinput gesture stream (tests/missioncontrol/replay.py) into input()->pointer()->processSwipe/PinchGesture...: the
    path a real touchpad takes after libinput (input filters, KWin's gesture recogniser, every registered gesture).
    SKEUOPEAR_MC_TIMESCALE=k plays it k times slower and divides measured speeds by k (time-dilated recording);
    SKEUOPEAR_MC_TEST_PASSIVE=1 registers no gesture (seam only: records the old on-release script as "before").
*/
#include <effect/effect.h>
#include <effect/effecthandler.h>
#include <effect/effecttogglablestate.h>

#include <input.h>
#include <input_event.h>
#include <input_event_spy.h>
#include <pointer_input.h>

#include "skeuopear_flick.h"
#include "skeuopear_gestures.h"

#include <QAction>
#include <QCoreApplication>
#include <QDBusConnection>
#include <QFile>
#include <QLoggingCategory>
#include <QPointer>
#include <QTimer>

#include <chrono>
#include <deque>
#include <memory>

Q_LOGGING_CATEGORY(SKMC, "skeuopear.missioncontrol", QtInfoMsg)

namespace KWin
{

class MissionControlEffect;

// Swipe boundaries straight from KWin's input stream, in order. The gesture shortcut's own "released" signal is a
// QUEUED QAction trigger, one per direction: after a stall (the nested KWin loading the Overview the first time: 0.8 s)
// it can run after the NEXT swipe already began, and then ended the wrong swipe (MC1 nested f1: left half open).
class MissionControlSpy : public InputEventSpy
{
public:
    explicit MissionControlSpy(MissionControlEffect *effect) : m_effect(effect) {}
    void swipeGestureBegin(PointerSwipeGestureBeginEvent *) override;
    void swipeGestureUpdate(PointerSwipeGestureUpdateEvent *) override;
    void swipeGestureEnd(PointerSwipeGestureEndEvent *) override;
    void swipeGestureCancelled(PointerSwipeGestureCancelEvent *) override;

private:
    MissionControlEffect *m_effect;
};

class MissionControlEffect : public Effect
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.skeuopear.MissionControlTest")

public:
    MissionControlEffect();
    ~MissionControlEffect() override;
    static bool supported();
    // event times (libinput's own clock; the replay stamps the recorded times): speed = finger speed, even when KWin
    // handles a burst of late events at once
    void gestureBegin(std::chrono::microseconds t)
    {
        m_eventTime = seconds(t);
        m_sawUpdate = false;
        finish(QStringLiteral("a new swipe began"));
    }
    void gestureUpdate(std::chrono::microseconds t)
    {
        m_eventTime = seconds(t);
        if (m_test && !m_sawUpdate) {
            // test: first libinput swipe-update of this swipe -> the frame trace starts here (MC2 start latency)
            m_sawUpdate = true;
            m_firstUpdate = std::chrono::steady_clock::now();
            m_traceUntil = m_firstUpdate + std::chrono::seconds(3);
            m_frames = 0;
            m_overviewSeen = false;
            effects->addRepaintFull();
            qCInfo(SKMC).nospace() << "skeuopear_missioncontrol: TRACE first-update";
        }
    }
    void gestureEnd(std::chrono::microseconds t, bool cancelled)
    {
        m_eventTime = seconds(t);
        finish(cancelled ? QStringLiteral("cancelled") : QStringLiteral("fingers lifted"));
    }
    // never paints (the Overview effect does); test only: in the chain for 3 s after a swipe's first update to log frames
    bool isActive() const override { return m_test && std::chrono::steady_clock::now() < m_traceUntil; }
    void postPaintScreen() override;

    static constexpr qreal s_commitAt = 0.5;        // slow release: past half way goes on (fast: skeuopear_flick.h)

public Q_SLOTS:
    Q_SCRIPTABLE QString replay(const QString &file);
    Q_SCRIPTABLE QString state() const;

private:
    enum class Mode { None, Ignored, Activate, Deactivate };
    void onProgress(bool up, qreal progress);
    void finish(const QString &why);
    double seconds(std::chrono::microseconds t) const { return t.count() / 1e6 / m_timescale; }
    QList<EffectTogglableState *> states() const;

    Mode m_mode = Mode::None;
    bool m_up = true;                 // direction of the swipe that decided the mode
    bool m_lastUp = true;             // direction of the latest progress (KWin reports reversals as the other gesture)
    QPointer<EffectTogglableState> m_state;
    Skeuopear::Flick::Tracker m_samples; // (seconds, progress toward the end 0..1)
    QAction *m_upAction = nullptr;     // KWin wants an action per gesture; the spy decides the end, so they do nothing
    QAction *m_downAction = nullptr;
    std::unique_ptr<MissionControlSpy> m_spy;
    double m_timescale = 1;
    double m_eventTime = 0;
    // test-only frame trace (SKEUOPEAR_MC_TEST=1): "TRACE frame" lines, ms since the swipe's first update
    bool m_test = false;
    bool m_sawUpdate = false;
    bool m_overviewSeen = false;
    int m_frames = 0;
    std::chrono::steady_clock::time_point m_firstUpdate, m_lastFrame, m_traceUntil;
};

MissionControlEffect::MissionControlEffect()
{
    m_upAction = new QAction(this);
    m_downAction = new QAction(this);
    m_spy = std::make_unique<MissionControlSpy>(this);
    input()->installInputEventSpy(m_spy.get());
    const bool test = qEnvironmentVariableIntValue("SKEUOPEAR_MC_TEST") == 1;
    m_test = test;
    // test only: SKEUOPEAR_MC_TEST_PASSIVE=1 keeps just the replay seam (the "before" recording: old script alone)
    if (!(test && qEnvironmentVariableIntValue("SKEUOPEAR_MC_TEST_PASSIVE") == 1)) {
        effects->registerTouchpadSwipeShortcut(SwipeDirection::Up, 3, m_upAction, [this](qreal p) { onProgress(true, p); });
        effects->registerTouchpadSwipeShortcut(SwipeDirection::Down, 3, m_downAction, [this](qreal p) { onProgress(false, p); });
    }
    if (test) {
        bool okScale = false;
        const double k = qEnvironmentVariable("SKEUOPEAR_MC_TIMESCALE").toDouble(&okScale);
        m_timescale = okScale && k > 0 ? k : 1;
        const bool ok = QDBusConnection::sessionBus().registerObject(QStringLiteral("/SkeuopearMissionControl"), this, QDBusConnection::ExportScriptableSlots);
        qCInfo(SKMC) << "skeuopear_missioncontrol: test seam" << (ok ? "exported" : "NOT exported") << "timescale" << m_timescale;
    }
    qCInfo(SKMC) << "skeuopear_missioncontrol: loaded in KWin" << QCoreApplication::applicationVersion();
}

MissionControlEffect::~MissionControlEffect()
{
    if (input()) {
        input()->uninstallInputEventSpy(m_spy.get());
    }
}

void MissionControlSpy::swipeGestureBegin(PointerSwipeGestureBeginEvent *e) { m_effect->gestureBegin(e->time); }
void MissionControlSpy::swipeGestureUpdate(PointerSwipeGestureUpdateEvent *e) { m_effect->gestureUpdate(e->time); }
void MissionControlSpy::swipeGestureEnd(PointerSwipeGestureEndEvent *e) { m_effect->gestureEnd(e->time, false); }
void MissionControlSpy::swipeGestureCancelled(PointerSwipeGestureCancelEvent *e) { m_effect->gestureEnd(e->time, true); }

bool MissionControlEffect::supported()
{
    const QString running = QCoreApplication::applicationVersion();
    if (running != QLatin1String(SKEUOPEAR_KWIN_VERSION)) {
        qCWarning(SKMC) << "skeuopear_missioncontrol: built for KWin" << SKEUOPEAR_KWIN_VERSION << "but KWin is" << running
                        << "- not loading (rebuild it; the skeuopear-overview-gesture script then opens the Overview on release)";
        return false;
    }
    return true;
}

// Overview's states in construction order (overvieweffect.cpp): desktop->Overview, Overview->Grid, desktop->Grid
QList<EffectTogglableState *> MissionControlEffect::states() const
{
    Effect *overview = effects->findEffect(QStringLiteral("overview"));
    if (!overview) {
        return {};
    }
    const auto list = overview->findChildren<EffectTogglableState *>(QString(), Qt::FindDirectChildrenOnly);
    return list.size() == 3 ? list : QList<EffectTogglableState *>{};
}

static const char *statusName(EffectTogglableState::Status s)
{
    switch (s) {
    case EffectTogglableState::Status::Inactive: return "inactive";
    case EffectTogglableState::Status::Activating: return "activating";
    case EffectTogglableState::Status::Deactivating: return "deactivating";
    case EffectTogglableState::Status::Active: return "active";
    case EffectTogglableState::Status::Stopped: return "stopped";
    }
    return "?";
}

void MissionControlEffect::onProgress(bool up, qreal progress)
{
    m_lastUp = up;
    if (m_mode == Mode::None) {
        // a new swipe: decide once what it does
        m_up = up;
        m_mode = Mode::Ignored;
        const auto st = states();
        const int fingers = Skeuopear::Gestures::missionControlFingers();
        Effect *overview = effects->findEffect(QStringLiteral("overview"));
        Effect *fs = effects->activeFullScreenEffect();
        QString why;
        if (fingers != 3) {
            why = QStringLiteral("MissionControlFingers=%1").arg(fingers);
        } else if (effects->desktopGridHeight() > 1) {
            why = QStringLiteral("%1 desktop rows (KWin's row switch)").arg(effects->desktopGridHeight());
        } else if (st.isEmpty()) {
            why = QStringLiteral("Overview effect not loaded");
        } else if (fs && fs != overview) {
            why = QStringLiteral("other full-screen effect");
        } else if (effects->isScreenLocked()) {
            why = QStringLiteral("screen locked");
        } else {
            EffectTogglableState *ov = st[0], *tr = st[1];
            using S = EffectTogglableState::Status;
            if (up && (ov->status() == S::Inactive || ov->status() == S::Activating)) {
                m_state = ov; m_mode = Mode::Activate;                 // desktop -> Overview
            } else if (!up && (tr->status() == S::Active || tr->status() == S::Deactivating)) {
                m_state = tr; m_mode = Mode::Deactivate;               // Grid -> Overview
            } else if (!up && (ov->status() == S::Active || ov->status() == S::Deactivating)) {
                m_state = ov; m_mode = Mode::Deactivate;               // Overview -> desktop
            } else {
                why = QStringLiteral("nothing to do (overview %1, grid transition %2)").arg(QLatin1String(statusName(ov->status())), QLatin1String(statusName(tr->status())));
            }
        }
        m_samples.clear();
        qCInfo(SKMC).nospace() << "skeuopear_missioncontrol: swipe " << (up ? "up" : "down") << " -> "
                               << (m_mode == Mode::Activate ? "open Overview"
                                   : m_mode == Mode::Deactivate ? (m_state == st.value(1) ? "Grid to Overview" : "close Overview")
                                                                : qPrintable(QStringLiteral("ignored: ") + why));
    }
    if ((m_mode != Mode::Activate && m_mode != Mode::Deactivate) || !m_state) {
        return;
    }
    // progress toward the end; fingers back past the start (the other direction) = 0
    const qreal q = std::clamp<qreal>(up == m_up ? progress : 0, 0, 1);
    const double t = m_eventTime;
    m_samples.add(t, q);
    const auto before = std::chrono::steady_clock::now();
    m_state->setStatus(m_mode == Mode::Activate ? EffectTogglableState::Status::Activating : EffectTogglableState::Status::Deactivating);
    m_state->setInProgress(true);
    m_state->setPartialActivationFactor(m_mode == Mode::Activate ? q : 1.0 - q);
    if (m_test) {
        // the first setStatus(Activating) builds the Overview's QML scene synchronously: its cost is start latency
        const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - before).count();
        if (ms > 2) {
            qCInfo(SKMC).nospace() << "skeuopear_missioncontrol: TRACE drive-blocked ms=" << ms;
        }
    }
    qCDebug(SKMC).nospace() << "skeuopear_missioncontrol: t=" << t << " q=" << q;
}

void MissionControlEffect::finish(const QString &why)
{
    const Mode mode = m_mode;
    QPointer<EffectTogglableState> state = m_state;
    m_mode = Mode::None;
    m_state.clear();
    if ((mode != Mode::Activate && mode != Mode::Deactivate) || !state) {
        return;
    }
    // speed over the last 80 ms (0 if the fingers rested longer before lifting: libinput sends no update when still)
    const double t = m_eventTime;
    const qreal q = m_samples.last();
    const qreal speed = m_samples.speed(t);
    const bool commit = Skeuopear::Flick::commit(q, speed, s_commitAt);
    m_samples.clear();
    const bool activate = (mode == Mode::Activate) == commit;
    if (activate) {
        state->activate();
        Q_EMIT state->activated();
    } else {
        state->deactivate();
        Q_EMIT state->deactivated();
    }
    qCInfo(SKMC).nospace() << "skeuopear_missioncontrol: release (" << qPrintable(why) << ") progress=" << q << " speed=" << speed << "/s "
                           << (Skeuopear::Flick::isFlick(speed) ? "fast" : "slow") << " -> " << (commit ? "goes on" : "springs back") << " (" << (activate ? "active" : "inactive") << ")";
}

void MissionControlEffect::postPaintScreen()
{
    effects->postPaintScreen();
    if (!m_test || !m_sawUpdate) {
        return;
    }
    const auto now = std::chrono::steady_clock::now();
    const bool ov = effects->activeFullScreenEffect() && effects->activeFullScreenEffect() == effects->findEffect(QStringLiteral("overview"));
    const double ms = std::chrono::duration<double, std::milli>(now - m_firstUpdate).count();
    const double gap = m_frames ? std::chrono::duration<double, std::milli>(now - m_lastFrame).count() : 0;
    m_lastFrame = now;
    m_frames++;
    const auto st = states();
    qCInfo(SKMC).nospace() << "skeuopear_missioncontrol: TRACE frame ms=" << ms << " gap=" << gap << " overview=" << ov
                           << " f=" << (st.isEmpty() ? -1 : st[0]->partialActivationFactor());
    if (ov && !m_overviewSeen) {
        m_overviewSeen = true;
        qCInfo(SKMC).nospace() << "skeuopear_missioncontrol: TRACE first-overview-frame ms=" << ms;
    }
}

QString MissionControlEffect::state() const
{
    const auto st = states();
    if (st.isEmpty()) {
        return QStringLiteral("no overview");
    }
    QStringList parts;
    for (auto *s : st) {
        parts << QStringLiteral("%1:%2").arg(QLatin1String(statusName(s->status()))).arg(s->partialActivationFactor(), 0, 'f', 3);
    }
    return parts.join(QLatin1Char(' '));
}

// replay file: one event per line "MS KIND FINGERS DX DY" (KIND: SB/SU/SE/SC swipe begin/update/end/cancel,
// PB/PU/PE pinch begin/update(DX = scale)/end); MS from the start of the file, played x timescale
QString MissionControlEffect::replay(const QString &file)
{
    QFile f(file);
    if (!f.open(QIODevice::ReadOnly | QIODevice::Text)) {
        return QStringLiteral("cannot open ") + file;
    }
    int n = 0;
    double lastMs = 0;
    const auto base = std::chrono::duration_cast<std::chrono::microseconds>(std::chrono::steady_clock::now().time_since_epoch());
    while (!f.atEnd()) {
        const QString line = QString::fromUtf8(f.readLine()).trimmed();
        if (line.isEmpty() || line.startsWith(QLatin1Char('#'))) {
            continue;
        }
        const QStringList p = line.split(QLatin1Char(' '), Qt::SkipEmptyParts);
        if (p.size() < 5) {
            continue;
        }
        const double ms = p[0].toDouble();
        const QString kind = p[1];
        const int fingers = p[2].toInt();
        const QPointF d(p[3].toDouble(), p[4].toDouble());
        lastMs = ms;
        n++;
        QTimer::singleShot(std::chrono::milliseconds(qRound64(ms * m_timescale)), Qt::PreciseTimer, this, [kind, fingers, d, t = base + std::chrono::microseconds(qRound64(ms * m_timescale * 1000))]() {
            auto *ptr = input()->pointer();
            if (kind == QLatin1String("SB")) ptr->processSwipeGestureBegin(fingers, t);
            else if (kind == QLatin1String("SU")) ptr->processSwipeGestureUpdate(d, t);
            else if (kind == QLatin1String("SE")) ptr->processSwipeGestureEnd(t);
            else if (kind == QLatin1String("SC")) ptr->processSwipeGestureCancelled(t);
            else if (kind == QLatin1String("PB")) ptr->processPinchGestureBegin(fingers, t);
            else if (kind == QLatin1String("PU")) ptr->processPinchGestureUpdate(d.x(), 0, QPointF(), t);
            else if (kind == QLatin1String("PE")) ptr->processPinchGestureEnd(t);
        });
    }
    qCInfo(SKMC) << "skeuopear_missioncontrol: replaying" << n << "events from" << file << "over" << lastMs * m_timescale << "ms";
    return QStringLiteral("%1 events, %2 ms").arg(n).arg(lastMs * m_timescale);
}

} // namespace KWin

#ifdef SKEUOPEAR_TEST_FAKE_IID
#undef EffectPluginFactory_iid
#define EffectPluginFactory_iid "org.kde.kwin.EffectPluginFactory" "6.8.3"
#endif
KWIN_EFFECT_FACTORY_SUPPORTED(KWin::MissionControlEffect, "metadata.json", return KWin::MissionControlEffect::supported();)

#include "missioncontrol.moc"
