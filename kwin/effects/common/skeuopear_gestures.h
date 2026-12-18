/*
    Skeuopear gesture settings — ONE reader for every C++ KWin plugin (MC1 2026-12-18; GEST1's Trackpad page writes the keys)
    SPDX-FileCopyrightText: 2026 Skeuopear contributors
    SPDX-License-Identifier: GPL-3.0-or-later

    skeuopearrc [Gestures] (~/.config wins over /etc/xdg, KConfig cascade; read again at every gesture start, so live):
      MissionControlFingers = 3 (default) | 4 | 0
          3: Skeuopear's skeuopear_missioncontrol effect drives KWin's Overview with 3-finger swipes up/down, following
             the fingers (KWin's own 4-finger swipes stay as they are);
          4: only KWin's own 4-finger Overview gesture (ours steps aside);
          0: no 3-finger Overview gesture (KWin's 4-finger one cannot be turned off from here).
      Before MC1 the switch was ThreeFingerOverview=true|false (TP2): honoured when MissionControlFingers is absent
      (false = 4), so a user's old choice is kept without any migration.
    QML scripts cannot include this: kwin/scripts/skeuopear-overview-gesture reads the same keys in the same order.
*/
#pragma once

#include <KConfigGroup>
#include <KSharedConfig>

namespace Skeuopear::Gestures
{

inline KConfigGroup group()
{
    auto cfg = KSharedConfig::openConfig(QStringLiteral("skeuopearrc"));
    cfg->reparseConfiguration();
    return cfg->group(QStringLiteral("Gestures"));
}

inline int missionControlFingers()
{
    const KConfigGroup g = group();
    if (g.hasKey("MissionControlFingers")) {
        const int n = g.readEntry("MissionControlFingers", 3);
        return (n == 3 || n == 4) ? n : 0;
    }
    return g.readEntry("ThreeFingerOverview", true) ? 3 : 4;
}

} // namespace Skeuopear::Gestures
