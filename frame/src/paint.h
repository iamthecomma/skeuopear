// Code-drawn paints, materials, beads, ornaments and shadows for the frame.
// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "recipe.h"

#include <KDecoration3/DecorationShadow>
#include <QImage>
#include <QPainter>

namespace Skeuopear
{

// paint = "#rrggbb[aa]" | {"gradient": [...], "positions": [...], "material": {...}, "grain": {...}, "image": "f.png"}
void fillPaint(QPainter *p, const QRectF &area, const QJsonValue &paint, const QString &recipeFile);

enum class BeadState { Normal, Hover, Pressed, Inactive, InactiveHover, Disabled };
void drawBead(QPainter *p, const QRectF &box, const Recipe &r, const QString &kind, BeadState st, bool glyph);

enum class OrnamentLayer { Shadow, Bar };
// win = the window outline in the painter's coordinates; bar = the title bar (Bar layer clip).
void drawOrnaments(QPainter *p, const Recipe &r, bool active, const QRectF &win, OrnamentLayer layer);
qreal ornamentReach(const Recipe &r); // how far ornaments stick out of the window (px)
qreal ornamentInward(const Recipe &r); // how far shadow-layer ornaments reach along the edges from a corner

// The "crt" case (recipe.crt): case fill + edge over the window outline, sunk bezel round client, chin vents + LED.
// win = window outline, c = its corners (already square when maximised), client = the client's rect.
void drawCrtCase(QPainter *p, const Recipe &r, bool active, const QRectF &win, const std::array<Corner, 4> &c, const QRectF &client);

std::shared_ptr<KDecoration3::DecorationShadow> shadowFor(const std::shared_ptr<const Recipe> &r, bool active);

} // namespace Skeuopear
