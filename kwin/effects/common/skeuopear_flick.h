/*
    Skeuopear gesture release rule — one rule for every multi-finger gesture (MC2 2026-12-18)
    SPDX-FileCopyrightText: 2026 Skeuopear contributors
    SPDX-License-Identifier: GPL-3.0-or-later

    The user (pack LP2, 2026-12-18): "if I make the movement fast, the animation follows its normal speed; if I make it
    slowly, I control the animation like the scrub wheel of a video, forward and back ... the animations tied to
    trackpad movements with more than one finger: Mission Control, the swipe right/left, the pinch, open and close."

    While the fingers are down the picture follows them both ways (each gesture does that itself). On release:
      fast  (|speed| >= s_flickSpeed gesture-lengths per second over the last 80 ms) -> goes the way the fingers moved:
            on to the end when they moved toward it, back when they moved back; the rest plays as the normal animation
      slow  -> where the fingers left it decides: past `commitAt` (each gesture's own: Mission Control 0.5, Spaces KWin's
            0.25) goes on, else back
    Speed is measured on event times (libinput's clock), so a burst of late events still reads the fingers' speed;
    fingers that rested longer than the window before lifting read 0 (libinput sends nothing while they are still).
    JS twin with the same numbers: kwin/scripts/skeuopear-overview-gesture/contents/ui/main.qml (flick*).
*/
#pragma once

#include <QtGlobal>

#include <algorithm>
#include <deque>
#include <utility>

namespace Skeuopear::Flick
{

constexpr double s_flickSpeed = 1.5;   // gesture-lengths per second (KWin swipe: 200 units = 1; his flicks: 6-11/s)
constexpr double s_speedWindow = 0.080; // seconds of samples the release speed is measured over

class Tracker
{
public:
    void clear() { m_samples.clear(); }
    bool empty() const { return m_samples.empty(); }
    double last() const { return m_samples.empty() ? 0 : m_samples.back().second; }
    // t in seconds, p = progress toward the end (any sign convention, kept as given)
    void add(double t, double p)
    {
        m_samples.emplace_back(t, p);
        while (m_samples.size() > 2 && m_samples[1].first < t - 0.25) {
            m_samples.pop_front();
        }
    }
    // progress per second over the last s_speedWindow before `now`; 0 if the fingers rested longer than that
    double speed(double now) const
    {
        if (m_samples.empty() || m_samples.back().first < now - s_speedWindow) {
            return 0;
        }
        const double end = m_samples.back().first;
        auto first = m_samples.front();
        for (const auto &s : m_samples) {
            if (s.first >= end - s_speedWindow) {
                first = s;
                break;
            }
        }
        // anchor one sample earlier when there is one, so a single fast step still has a time base
        for (auto it = m_samples.rbegin(); it != m_samples.rend(); ++it) {
            if (it->first < first.first) {
                first = *it;
                break;
            }
        }
        const double dt = end - first.first;
        return dt > 0.004 ? (m_samples.back().second - first.second) / dt : 0;
    }

private:
    std::deque<std::pair<double, double>> m_samples;
};

// true = on to the end. progress and speed are toward the end (speed < 0 = fingers moving back)
inline bool commit(double progress, double speed, double commitAt)
{
    if (std::abs(speed) >= s_flickSpeed) {
        return speed > 0;
    }
    return progress >= commitAt;
}

inline bool isFlick(double speed) { return std::abs(speed) >= s_flickSpeed; }

} // namespace Skeuopear::Flick
