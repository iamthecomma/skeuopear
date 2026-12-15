// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
#include "skeuoscroll.h"

#include <QtCore/QtMath>
#include <cmath>

namespace skeuoscroll
{

double Axis::rubber(double x, double viewSize, double c)
{
    /* Apple's rubber band: (1 - 1/(x*c/d + 1)) * d; d = half the view = the most it ever gives */
    const double d = qMax(1.0, viewSize * 0.5);
    const double a = qAbs(x);
    const double r = (1.0 - 1.0 / (a * c / d + 1.0)) * d;
    return x < 0 ? -r : r;
}

void Axis::setBounds(double lo, double hi, double viewSize)
{
    m_lo = lo;
    m_hi = qMax(lo, hi);
    m_view = viewSize;
    if (m_mode == Idle)
        m_p = qBound(m_lo, m_p, m_hi);
}

double Axis::position() const
{
    return qBound(m_lo, m_p, m_hi);
}

double Axis::overshoot() const
{
    if (m_p < m_lo)
        return rubber(m_p - m_lo, m_view, m_par->rubberC);
    if (m_p > m_hi)
        return rubber(m_p - m_hi, m_view, m_par->rubberC);
    return 0;
}

void Axis::begin()
{
    if (!scrollable())
        return;
    if (m_mode == Glide)
        m_p = m_target;
    m_v = 0;
    m_mode = Track;
}

void Axis::track(double d, double k)
{
    if (!scrollable() || d == 0)
        return;
    m_mode = Track;
    /* past an end the finger pulls 1:1: the part of the move beyond the end is divided by the app's speed factor */
    k = qMax(1.0, k);
    double np = m_p + d;
    if (np < m_lo)
        np = qMin(m_p, m_lo) + (np - qMin(m_p, m_lo)) / k;
    else if (np > m_hi)
        np = qMax(m_p, m_hi) + (np - qMax(m_p, m_hi)) / k;
    m_p = bounces() ? np : qBound(m_lo, np, m_hi);
}

void Axis::end(double velocity)
{
    if (m_mode != Track)
        return;
    const double v = qBound(-m_par->maxSpeed, velocity, m_par->maxSpeed);
    if (m_p < m_lo || m_p > m_hi) {
        if (bounces()) {
            m_mode = Spring;
            m_v = qBound(-3000.0, v, 3000.0);
        } else {
            m_p = position();
            m_mode = Idle;
            m_v = 0;
        }
    } else if (m_par->momentum && qAbs(v) >= m_par->minFling) {
        m_mode = Coast;
        m_v = v;
    } else {
        m_mode = Idle;
        m_v = 0;
    }
}

void Axis::wheel(double step)
{
    if (!scrollable() || step == 0)
        return;
    if (!m_par->smoothWheel) {
        m_p = qBound(m_lo, position() + step, m_hi);
        m_mode = Idle;
        m_v = 0;
        return;
    }
    const double base = m_mode == Glide ? m_target : position();
    m_target = qBound(m_lo, base + step, m_hi);
    if (m_mode != Glide)
        m_p = position();
    m_v = 0;
    m_mode = Glide;
}

void Axis::stop()
{
    m_p = position();
    m_v = 0;
    m_mode = Idle;
}

void Axis::syncExternal(double value)
{
    m_p = value;
    m_v = 0;
    m_mode = Idle;
}

bool Axis::step(double dt)
{
    const Params &c = *m_par;
    switch (m_mode) {
    case Coast: {
        const double lam = -std::log(c.decel) * 1000.0;
        const double e = std::exp(-lam * dt);
        const double np = m_p + m_v / lam * (1.0 - e);
        m_v *= e;
        if (np < m_lo || np > m_hi) {
            if (bounces()) {
                m_p = np;
                m_v = qBound(-1500.0, m_v, 1500.0);
                m_mode = Spring;
            } else {
                m_p = qBound(m_lo, np, m_hi);
                m_v = 0;
                m_mode = Idle;
            }
        } else {
            m_p = np;
        }
        if (m_mode == Coast && qAbs(m_v) < c.stopSpeed) {
            m_v = 0;
            m_mode = Idle;
        }
        break;
    }
    case Spring: {
        if (m_p >= m_lo && m_p <= m_hi) {
            m_mode = Idle;
            m_v = 0;
            break;
        }
        const double bound = m_p > m_hi ? m_hi : m_lo;
        const double x = m_p - bound, w = c.omega, e = std::exp(-w * dt);
        const double k = m_v + w * x;
        const double nx = (x + k * dt) * e;
        m_v = (m_v - w * k * dt) * e;
        m_p = bound + nx;
        if (qAbs(nx) < 0.25 && qAbs(m_v) < 8) {
            m_p = bound;
            m_v = 0;
            m_mode = Idle;
        }
        break;
    }
    case Glide: {
        m_target = qBound(m_lo, m_target, m_hi);
        m_p += (m_target - m_p) * (1.0 - std::exp(-dt * 1000.0 / c.wheelMs));
        if (qAbs(m_target - m_p) < 0.4) {
            m_p = m_target;
            m_mode = Idle;
        }
        break;
    }
    default:
        break;
    }
    return active();
}

void VelocityTracker::add(qint64 t, double dx, double dy)
{
    m_s.append({t, dx, dy});
    while (m_s.size() > 2 && m_s.first().t < t - 250)
        m_s.removeFirst();
}

QPointF VelocityTracker::velocity(qint64 now) const
{
    if (m_s.isEmpty() || now - m_s.last().t > 100)
        return {};
    const qint64 last = m_s.last().t;
    qint64 first = last;
    double sx = 0, sy = 0;
    for (const S &s : m_s)
        if (s.t >= last - 100) {
            first = qMin(first, s.t);
            sx += s.dx;
            sy += s.dy;
        }
    const double span = qBound<double>(40, last - first + 10, 110) / 1000.0;
    return {sx / span, sy / span};
}

Kind classify(const Input &in)
{
    if (in.phase == Input::Momentum)
        return Kind::Ignore; // the platform's own inertia: we make our own
    const bool touch = in.phase != Input::NoPhase || !in.pixel.isNull();
    if (touch) {
        if (in.phase == Input::Begin)
            return Kind::TouchBegin;
        if (in.phase == Input::End)
            return Kind::TouchEnd;
        return Kind::TouchMove;
    }
    return in.angle.isNull() ? Kind::Ignore : Kind::WheelNotch;
}

Scroller::Scroller(const Params *p)
    : m_par(p)
{
    m_ax[0].setParams(p);
    m_ax[1].setParams(p);
}

void Scroller::beginGesture()
{
    m_tracking = true;
    m_vt.reset();
    m_ax[0].begin();
    m_ax[1].begin();
}

void Scroller::endGesture(qint64 now)
{
    m_tracking = false;
    const QPointF v = m_vt.velocity(now);
    m_vt.reset();
    m_ax[0].end(v.x());
    m_ax[1].end(v.y());
    if (onApply)
        onApply();
    if (active() && m_clock)
        m_clock->request();
}

bool Scroller::handle(const Input &in, qint64 now)
{
    switch (classify(in)) {
    case Kind::Ignore:
        return in.phase == Input::Momentum && (m_tracking || active()); // swallow the platform's inertia while ours runs
    case Kind::TouchBegin:
        m_phaseless = false;
        beginGesture();
        return false;
    case Kind::TouchEnd:
        if (m_tracking)
            endGesture(now);
        return false;
    case Kind::TouchMove: {
        double d[2];
        if (!in.pixel.isNull()) {
            d[0] = -in.pixel.x();
            d[1] = -in.pixel.y();
        } else {
            d[0] = -in.angle.x() / 12.0;
            d[1] = -in.angle.y() / 12.0;
        }
        d[0] *= m_gain[0];
        d[1] *= m_gain[1];
        const bool can[2] = {d[0] != 0 && m_ax[0].scrollable(), d[1] != 0 && m_ax[1].scrollable()};
        if (!can[0] && !can[1])
            return false;
        if (!m_tracking) {
            m_phaseless = in.phase == Input::NoPhase;
            beginGesture();
        }
        for (int i = 0; i < 2; ++i)
            if (can[i])
                m_ax[i].track(d[i], m_gain[i]);
        m_vt.add(now, can[0] ? d[0] : 0, can[1] ? d[1] : 0);
        m_lastTouch = now;
        if (onApply)
            onApply();
        return true;
    }
    case Kind::WheelNotch: {
        bool took = false;
        const double a[2] = {in.angle.x(), in.angle.y()};
        for (int i = 0; i < 2; ++i) {
            if (a[i] == 0 || !m_ax[i].scrollable())
                continue;
            m_ax[i].wheel(-a[i] / 120.0 * m_notch[i]);
            took = true;
        }
        if (!took)
            return false;
        if (onApply)
            onApply();
        if (active() && m_clock)
            m_clock->request();
        return true;
    }
    }
    return false;
}

void Scroller::gapTimeout(qint64 now)
{
    if (m_tracking)
        endGesture(qMin(now, m_lastTouch));
}

void Scroller::tick(double dt)
{
    dt = qBound(0.0, dt, 0.05); // a stalled frame never jumps more than 50 ms of motion
    m_ax[0].step(dt);
    m_ax[1].step(dt);
    if (onApply)
        onApply();
    if (active() && m_clock)
        m_clock->request();
}

void Scroller::stop()
{
    m_tracking = false;
    m_ax[0].stop();
    m_ax[1].stop();
    if (onApply)
        onApply();
}

} // namespace skeuoscroll
