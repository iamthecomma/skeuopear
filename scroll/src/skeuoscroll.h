// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* Skeuopear scroll core (R1F spec §2): Mac-like wheel/touchpad scrolling maths with no Widgets or Qt Quick
   dependency. Front-ends (our QStyle, our Qt Quick style, the line-based coaster) feed it input events and a
   frame clock and apply what it outputs. Physics ported from fedora-mac-desktop's Kvantum momentum patch
   (the part the user approved by feel, 2026-11-11): coast = exponential decay, spring = critically damped,
   wheel glide = exponential approach, Apple's rubber band. */
#pragma once

#include <QtCore/QElapsedTimer>
#include <QtCore/QPointF>
#include <QtCore/QVector>
#include <functional>

namespace skeuoscroll
{

/* tokens.json "scroll" group (constants; Momentum/Bounce are personal switches) */
struct Params {
    double decel = 0.998;       // coast velocity factor per ms
    double omega = 13.0;        // spring angular frequency (1/s), critically damped
    double wheelMs = 70.0;      // wheel glide time constant (ms)
    double rubberC = 0.55;      // Apple rubber constant
    double stopSpeed = 20.0;    // px/s under which a coast ends
    double minFling = 30.0;     // px/s needed at lift-off to coast
    double maxSpeed = 12000.0;  // px/s
    int gapMs = 70;             // phase-less touchpad input: a gesture ends after this gap
    bool momentum = true;       // personal switch
    bool bounce = true;         // personal switch (needs momentum)
    bool smoothWheel = true;    // kdeglobals [KDE] SmoothScroll
};

class Axis
{
public:
    enum Mode { Idle, Track, Coast, Spring, Glide };

    void setParams(const Params *p) { m_par = p; }
    void setBounds(double lo, double hi, double viewSize);
    double lo() const { return m_lo; }
    double hi() const { return m_hi; }
    bool scrollable() const { return m_hi - m_lo > 0; }

    void begin();                       // fingers down: stop any motion, track 1:1
    void track(double delta, double k); // finger moved by delta (content px); k = app speed factor (past-end division)
    void end(double velocity);          // fingers up, velocity in px/s
    void wheel(double step);            // a wheel notch: glide by step px
    void stop();                        // halt where it is (inside bounds)
    void syncExternal(double value);    // someone else moved it: drop our motion

    bool step(double dtSeconds);        // advance one frame; returns true while moving

    Mode mode() const { return m_mode; }
    bool active() const { return m_mode == Coast || m_mode == Spring || m_mode == Glide; }
    double raw() const { return m_p; }
    double velocity() const { return m_v; }
    double position() const;            // always inside [lo, hi]
    double overshoot() const;           // visual offset past an end (Apple rubber), signed, |x| <= view/2

    static double rubber(double x, double viewSize, double c);

private:
    bool bounces() const { return m_par->momentum && m_par->bounce; }
    const Params *m_par = nullptr;
    double m_lo = 0, m_hi = 0, m_view = 0;
    double m_p = 0, m_v = 0, m_target = 0;
    Mode m_mode = Idle;
};

/* 100 ms window, span clamped to 40-110 ms (patch endGesture) */
class VelocityTracker
{
public:
    void reset() { m_s.clear(); }
    void add(qint64 tMs, double dx, double dy);
    QPointF velocity(qint64 nowMs) const; // px/s; zero if the last sample is older than 100 ms
private:
    struct S { qint64 t; double dx, dy; };
    QVector<S> m_s;
};

/* One input event as the front-end sees it (Qt's QWheelEvent fields, no QtGui dependency) */
struct Input {
    enum Phase { NoPhase, Begin, Update, End, Momentum };
    Phase phase = NoPhase;
    QPointF pixel;  // pixelDelta (touchpad)
    QPointF angle;  // angleDelta (1/8 degree; 120 = one notch)
};

enum class Kind { TouchBegin, TouchMove, TouchEnd, Ignore, WheelNotch };
Kind classify(const Input &in); // phase or pixelDelta = touchpad; angle-only, no phase = wheel; platform momentum ignored

/* Front-end hooks */
struct Clock {
    virtual ~Clock() = default;
    virtual void request() = 0; // call Scroller::tick(dt) at the next display frame
};

class Scroller
{
public:
    explicit Scroller(const Params *p);
    Axis &axis(int i) { return m_ax[i]; }
    const Axis &axis(int i) const { return m_ax[i]; }
    void setClock(Clock *c) { m_clock = c; }

    /* speed match: content px per touchpad px the app's own scrolling gives (per axis) */
    void setGain(int axis, double k) { m_gain[axis] = k; }
    /* notch size in px for a mouse wheel notch (per axis) */
    void setNotch(int axis, double px) { m_notch[axis] = px; }

    /* returns true if the event was consumed; nowMs = monotonic ms. Caller sets bounds first. */
    bool handle(const Input &in, qint64 nowMs);
    void gapTimeout(qint64 nowMs);  // the front-end's gap timer fired (phase-less input)
    bool needsGapTimer() const { return m_tracking && m_phaseless; }

    void tick(double dtSeconds);    // clock callback
    void stop();
    bool tracking() const { return m_tracking; }
    bool active() const { return m_ax[0].active() || m_ax[1].active(); }

    std::function<void()> onApply; // position()/overshoot() changed: the front-end applies them

private:
    void beginGesture();
    void endGesture(qint64 nowMs);
    const Params *m_par;
    Axis m_ax[2];
    VelocityTracker m_vt;
    Clock *m_clock = nullptr;
    double m_gain[2] = {1, 1};
    double m_notch[2] = {60, 60};
    bool m_tracking = false, m_phaseless = false;
    qint64 m_lastTouch = 0;
};

} // namespace skeuoscroll
