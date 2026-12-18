/*
    Skeuopear Spaces rubber band — C++ KWin effect (SPACES2 2026-12-18)
    SPDX-FileCopyrightText: 2026 Skeuopear contributors
    SPDX-License-Identifier: GPL-3.0-or-later

    The stuck switch (plan RUN1/R1H2.md, mechanism 1): with 2+ desktops every 3/4-finger sideways swipe starts KWin's
    Slide in gesture mode, also toward a side with no desktop. Slide then clamps its position into the grid, so the
    picture does not move with the fingers while Slide holds the screen ("it gets stuck"). On the Mac the same swipe
    stretches the Space a little and springs back.

    This effect registers the same touchpad swipes as KWin's virtual desktops (3 and 4 fingers, left/right). While the
    fingers move toward a side with NO desktop (no wrap-around) it moves every window of the Space (and the wallpaper)
    by a damped amount, Apple's rubber-band curve; on release it springs back. Toward a side WITH a desktop it does
    nothing: KWin's own swipe (one desktop per gesture, follows the fingers, switches past 25 %) stays in charge.
    It never switches desktops itself, so it cannot fight KWin's decision. Docks (menu bar, Dock) and windows on all
    desktops stay put, as in Slide.

    Fast flick (MC2 2026-12-18, the user's video-scrub rule, common/skeuopear_flick.h): KWin's own release switches
    only past 25 % of the way, whatever the speed. Slow = that stays (the picture follows the fingers both ways and
    where they leave it decides). Fast (>= 1.5 swipe-lengths/s over the last 80 ms) = the way the fingers moved: a
    flick toward a desktop switches even when short, a flick back stays even past 25 %. Done by an input spy that sees
    the fingers lift BEFORE KWin's gesture recogniser does and, only when KWin would decide the other way, feeds one
    extra swipe step that puts KWin's offset just across 25 % (0.26 / 0.24); KWin's own Slide release then plays.
    Switch: skeuopearrc [Gestures] SpacesRubberBand=true|false (read at every swipe start; ~/.config wins over
    /etc/xdg). Test seam (nested KWin has no touchpad): SKEUOPEAR_SPACES_TEST=1 exports /SkeuopearSpaces on KWin's
    D-Bus connection with testProgress(fingersLeft, progress) / testRelease(), which call the same two functions the
    gesture callbacks call.
*/
#include <effect/effect.h>
#include <effect/effecthandler.h>
#include <effect/effectwindow.h>

#include <core/output.h>
#include <input.h>
#include <input_event.h>
#include <input_event_spy.h>
#include <pointer_input.h>

#include "skeuopear_flick.h"

#include <KConfigGroup>
#include <KSharedConfig>

#include <QAction>
#include <QCoreApplication>
#include <QDBusConnection>
#include <QEasingCurve>
#include <QLoggingCategory>

#include <chrono>
#include <memory>
#include <cmath>

Q_LOGGING_CATEGORY(SKS, "skeuopear.spaces", QtInfoMsg)

namespace KWin
{

class SpacesEffect;

// the fingers lift: seen here before KWin's gesture recogniser (spies run before filters), so the flick can still
// change what KWin's release decides
class SpacesSpy : public InputEventSpy
{
public:
    explicit SpacesSpy(SpacesEffect *effect) : m_effect(effect) {}
    void swipeGestureBegin(PointerSwipeGestureBeginEvent *e) override;
    void swipeGestureUpdate(PointerSwipeGestureUpdateEvent *e) override;
    void swipeGestureEnd(PointerSwipeGestureEndEvent *e) override;

private:
    SpacesEffect *m_effect;
};

class SpacesEffect : public Effect
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.skeuopear.SpacesTest")

public:
    SpacesEffect();
    ~SpacesEffect() override
    {
        if (input()) {
            input()->uninstallInputEventSpy(m_spy.get());
        }
    }
    static bool supported();

    void prePaintScreen(ScreenPrePaintData &data) override;
    void prePaintWindow(RenderView *view, EffectWindow *w, WindowPrePaintData &data) override;
    bool paintWindow(const RenderTarget &renderTarget, const RenderViewport &viewport, EffectWindow *w, int mask,
                     const Region &deviceRegion, WindowPaintData &data) override;
    void postPaintScreen() override;
    bool isActive() const override;
    int requestedEffectChainPosition() const override { return 55; }

    // fraction of the screen width the Space is pulled at finger progress p (0..1 = 0..200 touchpad units, KWin's scale)
    static qreal rubber(qreal p)
    {
        // Apple's rubber band: (1 - 1 / (x * c / d + 1)) * d, x = finger travel as a fraction of the screen, c = 0.55,
        // d = how far it can ever go (0.2 screen). A full KWin swipe (p = 1) pulls 0.147 of the screen.
        constexpr qreal c = 0.55, d = 0.2;
        const qreal x = std::max<qreal>(0, p);
        return (1.0 - 1.0 / (x * c / d + 1.0)) * d;
    }

public Q_SLOTS:
    Q_SCRIPTABLE void testProgress(bool fingersLeft, double progress) { onProgress(fingersLeft, progress); }
    Q_SCRIPTABLE void testRelease() { onRelease(); }
    Q_SCRIPTABLE QString state() const
    {
        return QStringLiteral("pull=%1 springing=%2 gesture=%3").arg(m_pull, 0, 'f', 4).arg(m_springing).arg(int(m_gesture));
    }

    void spyBegin()
    {
        m_switch = false;
        m_flick.clear();
        if (m_test) { // test: 3 s of "TRACE slide" lines (where KWin's Slide draws the window titled "one")
            m_traceStart = std::chrono::steady_clock::now();
            m_traceUntil = m_traceStart + std::chrono::seconds(3);
            effects->addRepaintFull();
        }
    }
    void spyUpdate(std::chrono::microseconds t) { m_eventTime = t.count() / 1e6; }
    void spyEnd(std::chrono::microseconds t);

private:
    enum class Gesture { None, Over, Ignored };
    void onProgress(bool fingersLeft, qreal progress);
    void onRelease();
    bool edgeToward(bool fingersLeft) const;
    bool moves(const EffectWindow *w) const;

    qreal m_pull = 0;            // signed fraction of the screen width; - = content moves left
    Gesture m_gesture = Gesture::None;
    bool m_springing = false;
    qreal m_springFrom = 0;
    std::chrono::steady_clock::time_point m_springStart;
    std::chrono::milliseconds m_springDuration{0};
    QAction *m_releaseAction = nullptr;
    // flick (MC2): this swipe goes to a desktop KWin can switch to; progress toward it (KWin's offset, signed)
    std::unique_ptr<SpacesSpy> m_spy;
    bool m_switch = false;
    bool m_switchLeft = false;
    bool m_injecting = false;
    double m_eventTime = 0;
    Skeuopear::Flick::Tracker m_flick;
    bool m_test = false;
    bool m_traced = false;
    std::chrono::steady_clock::time_point m_traceStart, m_traceUntil;
};

void SpacesSpy::swipeGestureBegin(PointerSwipeGestureBeginEvent *) { m_effect->spyBegin(); }
void SpacesSpy::swipeGestureUpdate(PointerSwipeGestureUpdateEvent *e) { m_effect->spyUpdate(e->time); }
void SpacesSpy::swipeGestureEnd(PointerSwipeGestureEndEvent *e) { m_effect->spyEnd(e->time); }

void SpacesEffect::spyEnd(std::chrono::microseconds t)
{
    if (!m_switch || m_injecting || m_flick.empty()) {
        return;
    }
    m_switch = false;
    m_eventTime = t.count() / 1e6;
    constexpr double kwinAt = 0.25; // virtualdesktops.cpp GESTURE_SWITCH_THRESHOLD
    const double q = m_flick.last();
    const double speed = m_flick.speed(m_eventTime);
    m_flick.clear();
    if (q < 0) {
        return; // fingers back past where they started: KWin's other-direction swipe, already "back"
    }
    const bool kwin = q >= kwinAt;
    const bool ours = Skeuopear::Flick::commit(q, speed, kwinAt);
    qCInfo(SKS).nospace() << "skeuopear_spaces: release toward desktop progress=" << q << " speed=" << speed << "/s "
                          << (Skeuopear::Flick::isFlick(speed) ? "fast" : "slow") << " -> " << (ours ? "switch" : "stay")
                          << (ours == kwin ? "" : " (flick: KWin alone would not)");
    if (ours == kwin) {
        return;
    }
    // one extra swipe step to just across KWin's threshold, in KWin's units (200 = one desktop); fingers left = -x
    const double target = ours ? kwinAt + 0.01 : kwinAt - 0.01;
    const double dx = (target - q) * 200.0 * (m_switchLeft ? -1.0 : 1.0);
    m_injecting = true;
    input()->pointer()->processSwipeGestureUpdate(QPointF(dx, 0), t);
    m_injecting = false;
}

SpacesEffect::SpacesEffect()
{
    m_releaseAction = new QAction(this);
    connect(m_releaseAction, &QAction::triggered, this, &SpacesEffect::onRelease);
    // the same gestures as KWin's virtual desktops (virtualdesktops.cpp): all handlers of a gesture get its progress
    for (uint fingers : {3u, 4u}) {
        effects->registerTouchpadSwipeShortcut(SwipeDirection::Left, fingers, m_releaseAction, [this](qreal p) { onProgress(true, p); });
        effects->registerTouchpadSwipeShortcut(SwipeDirection::Right, fingers, m_releaseAction, [this](qreal p) { onProgress(false, p); });
    }
    m_test = qEnvironmentVariableIntValue("SKEUOPEAR_SPACES_TEST") == 1;
    m_spy = std::make_unique<SpacesSpy>(this);
    input()->installInputEventSpy(m_spy.get());
    if (qEnvironmentVariableIntValue("SKEUOPEAR_SPACES_TEST") == 1) {
        const bool ok = QDBusConnection::sessionBus().registerObject(QStringLiteral("/SkeuopearSpaces"), this, QDBusConnection::ExportScriptableSlots);
        qCInfo(SKS) << "skeuopear_spaces: test seam /SkeuopearSpaces" << (ok ? "exported" : "NOT exported");
    }
    qCInfo(SKS) << "skeuopear_spaces: loaded in KWin" << QCoreApplication::applicationVersion() << "factor" << effects->animationTimeFactor();
}

bool SpacesEffect::supported()
{
    const QString running = QCoreApplication::applicationVersion();
    if (running != QLatin1String(SKEUOPEAR_KWIN_VERSION)) {
        qCWarning(SKS) << "skeuopear_spaces: built for KWin" << SKEUOPEAR_KWIN_VERSION << "but KWin is" << running
                       << "- not loading (rebuild it; KWin's own swipe stays, without the rubber band)";
        return false;
    }
    return true;
}

// no desktop to go to on that side? (fingers left = toward the desktop on the right, as in KWin's gestureReleasedX)
bool SpacesEffect::edgeToward(bool fingersLeft) const
{
    const int width = effects->desktopGridWidth();
    if (width <= 1) {
        return true; // one desktop: KWin's swipe does nothing at all, so both sides are an end
    }
    if (effects->optionRollOverDesktops()) {
        return false;
    }
    const int x = effects->desktopGridCoords(effects->currentDesktop()).x();
    return fingersLeft ? x >= width - 1 : x <= 0;
}

void SpacesEffect::onProgress(bool fingersLeft, qreal progress)
{
    if (m_gesture == Gesture::None) {
        // a new swipe: decide once whether it is ours
        auto cfg = KSharedConfig::openConfig(QStringLiteral("skeuopearrc"));
        cfg->reparseConfiguration();
        // Reduce Motion (MOTION1, skeuopearrc [Motion] ReduceMotion): no rubber band either; desktop switches are fades then
        const bool on = cfg->group(QStringLiteral("Gestures")).readEntry("SpacesRubberBand", true)
            && !cfg->group(QStringLiteral("Motion")).readEntry("ReduceMotion", false);
        Effect *fs = effects->activeFullScreenEffect();
        const bool otherEffect = fs && fs != effects->findEffect(QStringLiteral("slide")) && fs != this;
        const bool ours = on && !otherEffect && !effects->isScreenLocked() && edgeToward(fingersLeft);
        m_gesture = ours ? Gesture::Over : Gesture::Ignored;
        // KWin's own switch toward a desktop: the flick rule watches it (independent of the rubber-band switch)
        m_switch = !m_injecting && !otherEffect && !effects->isScreenLocked() && effects->desktopGridWidth() > 1 && !edgeToward(fingersLeft);
        m_switchLeft = fingersLeft;
        qCInfo(SKS).nospace() << "skeuopear_spaces: swipe start fingers=" << (fingersLeft ? "left" : "right")
                              << " desktop=" << effects->desktopGridCoords(effects->currentDesktop()).x() + 1 << "/" << effects->desktopGridWidth()
                              << " -> " << (ours ? "rubber band" : on ? (otherEffect ? "ignored (other full-screen effect)" : "KWin's switch") : "ignored (SpacesRubberBand=false)");
    }
    if (m_switch && !m_injecting) {
        m_flick.add(m_eventTime, fingersLeft == m_switchLeft ? progress : -progress);
    }
    if (m_gesture != Gesture::Over) {
        return;
    }
    m_springing = false;
    m_pull = (fingersLeft ? -1.0 : 1.0) * rubber(progress);
    effects->addRepaintFull();
}

void SpacesEffect::onRelease()
{
    const Gesture g = m_gesture;
    m_gesture = Gesture::None;
    if (g != Gesture::Over || m_pull == 0) {
        return;
    }
    // spring back: Mac-like settle, longer the further it was pulled (180..320 ms at factor 1)
    m_springFrom = m_pull;
    m_springStart = std::chrono::steady_clock::now();
    const int ms = 180 + int(std::min<qreal>(1, std::abs(m_pull) / rubber(1)) * 140);
    m_springDuration = std::chrono::milliseconds(animationTime(std::chrono::milliseconds(ms)));
    m_springing = m_springDuration.count() > 0;
    if (!m_springing) {
        m_pull = 0;
    }
    qCInfo(SKS).nospace() << "skeuopear_spaces: release pull=" << m_springFrom << " spring " << m_springDuration.count() << " ms";
    effects->addRepaintFull();
}

void SpacesEffect::prePaintScreen(ScreenPrePaintData &data)
{
    m_traced = false;
    if (m_springing) {
        const auto elapsed = std::chrono::duration<qreal, std::milli>(std::chrono::steady_clock::now() - m_springStart).count();
        const qreal t = std::min<qreal>(1, elapsed / m_springDuration.count());
        m_pull = m_springFrom * (1.0 - QEasingCurve(QEasingCurve::OutCubic).valueForProgress(t));
        if (t >= 1) {
            m_springing = false;
            m_pull = 0;
            qCInfo(SKS) << "skeuopear_spaces: settled";
        }
    }
    if (m_pull != 0) {
        data.mask |= PAINT_SCREEN_WITH_TRANSFORMED_WINDOWS;
    }
    effects->prePaintScreen(data);
}

bool SpacesEffect::moves(const EffectWindow *w) const
{
    if (w->isDock()) {
        return false;                       // menu bar and Dock stay, as in Slide
    }
    if (w->isOnAllDesktops()) {
        return w->isDesktop();              // the wallpaper moves with its Space; sticky windows stay
    }
    return true;
}

void SpacesEffect::prePaintWindow(RenderView *view, EffectWindow *w, WindowPrePaintData &data)
{
    if (m_pull != 0 && moves(w)) {
        data.setTransformed();
    }
    effects->prePaintWindow(view, w, data);
}

bool SpacesEffect::paintWindow(const RenderTarget &renderTarget, const RenderViewport &viewport, EffectWindow *w, int mask,
                               const Region &deviceRegion, WindowPaintData &data)
{
    if (m_test && !m_traced && w->caption() == QLatin1String("one") && std::chrono::steady_clock::now() < m_traceUntil) {
        m_traced = true;
        qCInfo(SKS).nospace() << "skeuopear_spaces: TRACE slide ms=" << std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - m_traceStart).count()
                              << " x=" << w->x() + data.xTranslation() << " width=" << effects->virtualScreenSize().width();
    }
    if (m_pull != 0 && moves(w)) {
        const auto *out = w->screen();
        const qreal width = out ? out->geometry().width() : effects->virtualScreenSize().width();
        data += QPoint(qRound(m_pull * width), 0);
    }
    return effects->paintWindow(renderTarget, viewport, w, mask, deviceRegion, data);
}

void SpacesEffect::postPaintScreen()
{
    if (m_pull != 0 || m_springing) {
        effects->addRepaintFull();
    }
    effects->postPaintScreen();
}

bool SpacesEffect::isActive() const
{
    return m_pull != 0 || m_springing || (m_test && std::chrono::steady_clock::now() < m_traceUntil);
}

} // namespace KWin

#ifdef SKEUOPEAR_TEST_FAKE_IID
#undef EffectPluginFactory_iid
#define EffectPluginFactory_iid "org.kde.kwin.EffectPluginFactory" "6.8.3"
#endif
KWIN_EFFECT_FACTORY_SUPPORTED(KWin::SpacesEffect, "metadata.json", return KWin::SpacesEffect::supported();)

#include "spaces.moc"
