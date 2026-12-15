// SPDX-License-Identifier: GPL-2.0-or-later
// Rule G (R1L2) for toolbar icons: one scale per icon from its visible box and solid area. See style/tools/toolbar_optical.py.
#pragma once
#include <QIcon>
#include <QPointF>

namespace Skeuopear::Optical
{
struct Fit {
    qreal scale = 1.0; // multiply the nominal icon size by this
    QPointF centre {0.5, 0.5}; // centre of the visible box, fraction of the icon square
};
// cached per icon (cacheKey) and box size; never < 0.75 or > 1.40, longest visible side <= 0.90 of the box
Fit fit(const QIcon &icon, int box);
}
