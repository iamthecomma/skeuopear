// macdock — icons for QML: "image://icon/<theme name or path>" from the icon theme, and
// "image://thumb/<file path>" small previews of pictures (decoded in a worker thread, at the size shown).
#pragma once

#include <QQuickImageProvider>

class IconProvider : public QQuickImageProvider
{
public:
    IconProvider();
    QPixmap requestPixmap(const QString &id, QSize *size, const QSize &requestedSize) override;
};

class ThumbProvider : public QQuickImageProvider
{
public:
    ThumbProvider();
    QImage requestImage(const QString &id, QSize *size, const QSize &requestedSize) override;
};
