#include "iconprovider.h"

#include "iconsize.h"

#include <QCache>
#include <QFile>
#include <QMutex>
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
    // rule G (IconSize): every icon looks the same size on both axes, whatever theme drew it; cached per name + size.
    // SKEUOPEAR_ICON_RULE=off shows the icons as the theme draws them (for before/after pictures).
    static QMutex lock;
    static QCache<QString, QImage> cache(400);
    static const bool off = qEnvironmentVariable("SKEUOPEAR_ICON_RULE") == QLatin1String("off");
    const QString key = id + QLatin1Char('@') + QString::number(want.width()) + QLatin1Char('x') + QString::number(want.height());
    QImage img;
    {
        QMutexLocker l(&lock);
        if (QImage *hit = cache.object(key)) img = *hit;
    }
    if (img.isNull()) {
        // DPR 1: QML's sourceSize is already the raster size; icon.pixmap(want) on a scale-2 screen returned a 2x image
        // with DPR 2, which normalise() then painted at twice the offset (icons cut on the right; nested, R1I2 2026-12-15)
        QPixmap pm = icon.pixmap(want, 1.0);
        if (pm.size() != want && !pm.isNull()) {
            pm = pm.scaled(want, Qt::KeepAspectRatio, Qt::SmoothTransformation);
        }
        img = pm.toImage();
        if (!off && img.width() == img.height()) img = IconSize::normalise(img);
        QMutexLocker l(&lock);
        cache.insert(key, new QImage(img));
    }
    if (size) *size = img.size();
    return QPixmap::fromImage(img);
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
