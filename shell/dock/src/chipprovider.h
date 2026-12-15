// macdock — Pearluminium's Launchpad chips (the wooden table, D2; user's answer 2026-11-25): every app rides on a round
// chip coloured from the app's own icon, "custom for each icon and automatic, and preloaded".
//
//   image://chip/<icon theme name or absolute path>   (QML gives sourceSize = the picture's pixel size)
//
// One picture per app: the chip's shadow on the felt, the chip (its colour from the icon's palette, lit from the upper
// left like the whole table), its sunken face, the icon's own shadow on that face and the icon itself, fitted inside the
// face by where the icon really has paint (never cropped). Drawn once per app and size in a loader thread (QML's
// asynchronous Image), kept here; the tiles of every page exist from the start, so all chips are ready before Launchpad
// first opens. No blur at run time: the shadows are blurred once, here.
#pragma once

#include <QColor>
#include <QHash>
#include <QImage>
#include <QMutex>
#include <QQuickImageProvider>

class ChipProvider : public QQuickImageProvider
{
public:
    ChipProvider();
    QImage requestImage(const QString &id, QSize *size, const QSize &requestedSize) override;

    // the picture is the chip plus room for its shadow: chip diameter = picture size / Canvas
    static constexpr qreal Canvas = 1.56;

    struct Analysis {
        QColor chip = QColor::fromHslF(0.6, 0.08, 0.27);   // the chip's colour (graphite until the icon says otherwise)
        qreal reach = 0.5;  // farthest painted pixel from the icon's centre, in icon widths
        qreal extent = 1;   // the painted part's larger side, in icon widths
    };
    // what the chip needs to know about an icon (exposed for tools/tests)
    static Analysis analyse(const QImage &icon);
    static QImage render(const QString &iconName, int px);

private:
    QMutex m_lock;
    QHash<QString, QImage> m_cache;
};
