#include "iconprovider.h"

#include <QFile>
#include <QIcon>
#include <QImageReader>
#include <QUrl>

IconProvider::IconProvider()
    : QQuickImageProvider(QQuickImageProvider::Pixmap)
{
}

QPixmap IconProvider::requestPixmap(const QString &idIn, QSize *size, const QSize &requestedSize)
{
    const QString id = QUrl::fromPercentEncoding(idIn.toUtf8());
    const QSize want = requestedSize.isValid() && !requestedSize.isEmpty() ? requestedSize : QSize(64, 64);
    QIcon icon;
    if (id.startsWith(QLatin1Char('/')) && QFile::exists(id)) {
        icon = QIcon(id);
    } else {
        icon = QIcon::fromTheme(id);
        if (icon.isNull()) icon = QIcon::fromTheme(QStringLiteral("application-x-executable"));
    }
    QPixmap pm = icon.pixmap(want);
    if (pm.size() != want && !pm.isNull()) {
        pm = pm.scaled(want, Qt::KeepAspectRatio, Qt::SmoothTransformation);
    }
    if (size) *size = pm.size();
    return pm;
}

ThumbProvider::ThumbProvider()
    : QQuickImageProvider(QQuickImageProvider::Image, QQmlImageProviderBase::ForceAsynchronousImageLoading)
{
}

QImage ThumbProvider::requestImage(const QString &idIn, QSize *size, const QSize &requestedSize)
{
    const QString path = QUrl::fromPercentEncoding(idIn.toUtf8());
    QImageReader reader(path);
    reader.setAutoTransform(true);
    const QSize want = requestedSize.isValid() && !requestedSize.isEmpty() ? requestedSize : QSize(128, 128);
    const QSize full = reader.size();
    if (full.isValid()) reader.setScaledSize(full.scaled(want, Qt::KeepAspectRatio));
    QImage img = reader.read();
    if (size) *size = img.size();
    return img;
}
