// Frame recipe: everything the frame draws, read from JSON (see frame/recipes/README.md).
// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <KConfigWatcher>
#include <KDecoration3/DecorationButton>
#include <QColor>
#include <QJsonObject>
#include <QJsonValue>
#include <QList>
#include <QMap>
#include <QMarginsF>
#include <QObject>
#include <QPainterPath>
#include <QString>
#include <array>
#include <memory>

namespace Skeuopear
{

struct Corner {
    enum Shape { Round, Square, Chamfer };
    Shape shape = Round;
    qreal r = 4;
    qreal clipRadius() const { return shape == Square ? 0 : r; }
};

struct ShadowLayer {
    qreal blur = 10; // gaussian sigma, px at 1x
    qreal alpha = 150.0 / 255.0;
    qreal dx = 0, dy = 8, spread = 0;
    QColor color = Qt::black;
};

struct StateSpec {
    QJsonValue barFill; // a paint (see paint.h)
    QColor highlight, line, hairline, title, body;
    qreal barAlpha = 1.0;
    QList<ShadowLayer> shadow;
};

struct Ornament {
    QString kind; // corner_guard | ribbon | stitch | badge
    QJsonObject p;
};

struct Recipe {
    QString id, name, file;
    qreal titlebar = 24, resizeOnly = 4, hairline = 1;
    QMarginsF border; // left, top(unused: titlebar), right, bottom
    std::array<Corner, 4> corners; // top-left, top-right, bottom-right, bottom-left (KDecoration3::BorderRadius order)
    StateSpec active, inactive;
    qreal titlePx = 13;
    int titleWeight = 400;
    QString titleAlign = QStringLiteral("center");
    QString titleFamily; // empty = the system title font
    qreal titleShadowDy = -1;
    QColor titleShadow = QColor(0, 0, 0, 140);
    QString buttonStyle = QStringLiteral("bead");
    qreal diameter = 14, gap = 9, inset = 9;
    bool recipeLayout = true;
    QList<KDecoration3::DecorationButtonType> left, right;
    bool hoverGroup = true;
    QString maximizeGlyph = QStringLiteral("plus");
    QMap<QString, std::array<QColor, 3>> beads; // close, minimize, maximize, inactive: highlight, base, dark
    QMap<QString, QColor> glyph;
    bool blur = false;
    QList<Ornament> ornaments;
    QJsonObject raw;

    const StateSpec &state(bool isActive) const { return isActive ? active : inactive; }
    bool opaque() const { return active.barAlpha >= 1.0 && inactive.barAlpha >= 1.0 && !blur; }
};

// The frame outline with the recipe's four corners.
QPainterPath framePath(const QRectF &r, const std::array<Corner, 4> &c);

// Emits changed() when skeuopearrc [Frame] changes through KConfig (kwriteconfig6 --notify, Settings): open frames
// then take currentRecipe() again. Plain file edits reach new frames (mtime check in currentRecipe()).
class UserSettings : public QObject
{
    Q_OBJECT
public:
    static UserSettings *self();
Q_SIGNALS:
    void changed();

private:
    UserSettings();
    KConfigWatcher::Ptr m_watcher;
};

// Name or path from $SKEUOPEAR_FRAME_RECIPE, else ~/.config/skeuopear/frame.json {"recipe": ...}, else "skeuopear".
// User corner radii (skeuopearrc [Frame] TopCornerRadius/BottomCornerRadius) override the recipe's.
// Cached by file mtime; "extends" merges the parent recipe first (deep merge, child wins).
std::shared_ptr<const Recipe> currentRecipe();
QString recipeError();

} // namespace Skeuopear
