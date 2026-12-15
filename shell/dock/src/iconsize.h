// SPDX-License-Identifier: GPL-3.0-or-later
// Skeuopear Dock — icon size rule G (round SKEUOPEAR R1L2, decided by the user in pack D5, 2026-12-15).
// Every icon is scaled so it LOOKS the same size as its neighbours on both axes, whatever theme drew it:
//   scale = T / sqrt( sqrt(w*h) * sqrt(solid) )        half bounding box (both axes), half solid area (optical weight)
//   longest visible side <= 0.90 of the box, never past the box, clamp 0.75..1.40, recentred on the visible box.
// w, h = visible bbox (alpha > 96, so soft shadows don't count); solid = silhouette with holes filled and gaps under
// 6 % of the box closed. Same numbers as shell/dock/iconsize/measure.py (the study); T: see iconsize.cpp.
#pragma once

#include <QImage>

namespace IconSize {

struct Footprint {
    double w = 0, h = 0;     // visible bbox, fraction of the box
    double cx = 0.5, cy = 0.5;
    double solid = 0;        // solid area, fraction of the box
    bool empty = true;
};

Footprint measure(const QImage &img);          // img: square, any format (converted to ARGB32 premultiplied)
double scaleFor(const Footprint &f);           // rule G scale factor (1 = unchanged)
// the icon redrawn into a transparent box of the same size: scaled by rule G and centred on its visible box
QImage normalise(const QImage &img, Footprint *out = nullptr, double *scaleOut = nullptr);
double target();                               // T (env SKEUOPEAR_ICON_T overrides, for the review sheet)

}
