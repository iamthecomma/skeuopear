// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Skeuopear's own drawing primitives (faces, fields, tracks, knobs, menus). Every colour, radius and alpha comes from
// skeuopeartokens.h (generated from design/tokens.json). Breeze's Helper calls these instead of its flat outlines.
#pragma once

#include <QColor>
#include <QFontMetricsF>
#include <QPainter>
#include <QRectF>

namespace Skeuopear::Face
{
enum class Kind {
    Control, // normal push button / combo / tool button
    Default, // default (blue) push button, checked check/radio boxes
    Pressed, // pressed control
    Selected, // checked segment (toolbar view switcher, selected tab)
    Band, // tool buttons inside the toolbar band
};

struct State {
    bool enabled = true;
    bool hovered = false;
    bool activeWindow = true;
};

// glossy rounded face: etch below, black edge, top→bottom gradient, top gloss line; rect = outer edge
void face(QPainter *painter, const QRectF &rect, qreal radius, Kind kind, const State &state, bool etch = true);
// the same face clipped to a segment of a group (first/middle/last/only); sides tell which corners are round
void segment(QPainter *painter, const QRectF &rect, qreal radius, Kind kind, const State &state, bool roundLeft, bool roundRight, bool separatorRight);
// square text field: dark fill, inner shadow at the top, edge, light etch below
void field(QPainter *painter, const QRectF &rect, qreal radius, bool enabled, bool focused);
// focus ring drawn inside/around a rect (accent, alpha from tokens)
void focusRing(QPainter *painter, const QRectF &rect, qreal radius);
// sunken track (slider groove, progress groove)
void track(QPainter *painter, const QRectF &rect, qreal radius);
// accent fill inside a track (progress value, slider value)
void trackFill(QPainter *painter, const QRectF &rect, qreal radius, bool enabled);
// round knob (slider handle)
void knob(QPainter *painter, const QRectF &rect, const State &state, bool pressed);
// thin scroll thumb, no groove
void scrollThumb(QPainter *painter, const QRectF &rect, bool hovered);
// menu / popup panel and the highlighted menu row
// flatEdges: square corners there (a menu hanging from the top bar: flat top, SC1/decidido.2)
void menuPanel(QPainter *painter, const QRectF &rect, bool hasAlpha, Qt::Edges flatEdges = {});
void menuHighlight(QPainter *painter, const QRectF &rect);
// group box / tab pane: black at groupbox.bg_alpha + 0.06, white edge at groupbox.edge_alpha (same as the Kvantum skin)
void groupPanel(QPainter *painter, const QRectF &rect);
// document-mode tab (Konsole, Dolphin tabs): flat grey strip, the selected tab takes the page colour (D2 look B)
void documentTab(QPainter *painter, const QRectF &rect, bool selected, bool hovered, bool last);
// tooltip panel
void tooltipPanel(QPainter *painter, const QRectF &rect);
// list header section
void headerSection(QPainter *painter, const QRectF &rect, bool sorted, bool lastSection);
// accent selection band for item views (sidebar rows, lists)
void selection(QPainter *painter, const QRectF &rect, bool active, qreal radius);

// y offset (whole px) that moves text laid out with Qt::AlignVCenter so that its capitals sit centred on the
// rect's middle line (RUN 1 pack D1: "capitals centred, whole pixel").
int capCentreOffset(const QRectF &rect, const QFontMetricsF &metrics);

// colours of a face kind (top, bottom), with hover/inactive rules from tokens.derive
QColor faceTop(Kind kind, const State &state);
QColor faceBottom(Kind kind, const State &state);
QColor textColor(Kind kind, bool enabled);
}
