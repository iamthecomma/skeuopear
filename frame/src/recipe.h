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

class QTimer;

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

// "crt": the window drawn as a monitor case (Konsole, review 2 R2-4 case A): a case-coloured frame with the title on
// it, a sunk bezel round the client, a chin with vents and a power LED. Inactive = the case greyer, LED off.
struct Crt {
    bool on = false;
    QList<QPair<qreal, QColor>> caseStops, bezelStops; // vertical gradients (whole window / bezel ring)
    QColor edge, shine, bezelEdge, screenEdge;
    qreal edgeWidth = 1.5, bezelRadius = 9;
    int vents = 6;
    qreal ventX = 18, ventW = 3, ventH = 10, ventGap = 7;
    QColor vent, ventShine;
    qreal ledX = 22, ledR = 4.5;
    QColor ledHi, led, ledLo, ledOff;
    qreal inactiveDesaturate = 0.45, inactiveDarken = 0.06;
};

struct Recipe {
    QString id, name, file;
    qreal titlebar = 24, resizeOnly = 4, hairline = 1;
    qreal bezel = 0; // metrics.bezel: extra border on all four sides, between the frame and the client
    bool keepMaximized = false; // metrics.maximized "keep": borders stay when maximised (corners go square)
    bool userCorners = true; // corners.user false: skeuopearrc corner radii do not apply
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
    Crt crt;
    QJsonObject raw;

    const StateSpec &state(bool isActive) const { return isActive ? active : inactive; }
    bool opaque() const { return active.barAlpha >= 1.0 && inactive.barAlpha >= 1.0 && !blur; }
};

// The frame outline with the recipe's four corners.
QPainterPath framePath(const QRectF &r, const std::array<Corner, 4> &c);

// Emits changed() when the corner radii in ~/.config/skeuopearrc [Frame] change, through KConfig (kwriteconfig6
// --notify, Settings) or a plain file edit; back-to-back writes give one changed(). Open frames then take
// currentRecipe() again.
class UserSettings : public QObject
{
    Q_OBJECT
public:
    static UserSettings *self();
Q_SIGNALS:
    void changed();

private:
    UserSettings();
    void check();
    KConfigWatcher::Ptr m_watcher;
    QTimer *m_settle = nullptr;
    qreal m_top = -1, m_bottom = -1; // last radii seen (-1 = the recipe's own)
};

// Name or path from $SKEUOPEAR_FRAME_RECIPE, else skeuopear/frame.json {"recipe": ...} (~/.config wins over
// $XDG_CONFIG_DIRS, e.g. /etc/xdg), else "skeuopear".
// User corner radii (skeuopearrc [Frame] TopCornerRadius/BottomCornerRadius) override the recipe's.
// Cached by file mtime; "extends" merges the parent recipe first (deep merge, child wins).
std::shared_ptr<const Recipe> currentRecipe();

// Per-app recipe: windowClass ("resourceName resourceClass", e.g. "konsole org.kde.konsole") is looked up word by word
// in frame.json "apps" (merged along the cascade) {"org.kde.konsole": "konsole-crt"}, then in per-app.json of the recipe dirs; no match (or
// $SKEUOPEAR_FRAME_APPS=off) = currentRecipe().
std::shared_ptr<const Recipe> recipeFor(const QString &windowClass);
QString recipeError();

} // namespace Skeuopear
