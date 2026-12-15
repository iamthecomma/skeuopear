// SPDX-License-Identifier: GPL-3.0-or-later
#include "quicklook.h"

#include <KIO/Global>
#include <KIO/PreviewJob>
#include <LayerShellQt/Window>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QFontDatabase>
#include <QGuiApplication>
#include <QIcon>
#include <QImageReader>
#include <QKeyEvent>
#include <QLocale>
#include <QMimeDatabase>
#include <QPainter>
#include <QPainterPath>
#include <QScreen>

namespace {
constexpr int kPad = 14;       // inner padding
constexpr int kCaption = 30;   // file name strip at the bottom
constexpr int kTextLines = 60;
constexpr int kBig = 256;      // icon / thumbnail size for "other" files
const QColor kFill(0x1b, 0x1c, 0x1e, 247); // #1b1c1e at 97 %
const QColor kEdge(255, 255, 255, 31);     // rgba(255,255,255,0.12)
}

QuickLookPanel::QuickLookPanel(bool layerShell)
{
    setWindowFlags(Qt::FramelessWindowHint | Qt::Tool);
    setAttribute(Qt::WA_TranslucentBackground);
    setWindowTitle(QStringLiteral("Quick Look"));
    setFocusPolicy(Qt::StrongFocus);
    if (layerShell) {
        createWinId();
        if ((m_layer = LayerShellQt::Window::get(windowHandle()))) {
            m_layer->setScope(QStringLiteral("skeuopear-quicklook"));
            m_layer->setLayer(LayerShellQt::Window::LayerOverlay);
            m_layer->setAnchors(LayerShellQt::Window::AnchorNone); // no anchors: the compositor centres the surface
            m_layer->setExclusiveZone(0);
            m_layer->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityExclusive);
        }
    }
    m_anim.setDuration(150);
    m_anim.setEasingCurve(QEasingCurve::OutCubic);
    connect(&m_anim, &QVariantAnimation::valueChanged, this, [this](const QVariant &v) {
        m_t = v.toReal();
        update();
    });
    connect(&m_anim, &QVariantAnimation::finished, this, [this] {
        if (!m_closing)
            return;
        m_closing = false;
        hide();
        Q_EMIT closed();
    });
}

QSize QuickLookPanel::maxArea() const
{
    const QScreen *s = screen() ? screen() : QGuiApplication::primaryScreen();
    const QSize g = s ? s->geometry().size() : QSize(1280, 800);
    return {int(g.width() * 0.8), int(g.height() * 0.7)}; // ~70 % of the screen height at most
}

void QuickLookPanel::applySize(const QSize &s)
{
    resize(s);
    if (m_layer)
        m_layer->setDesiredSize(s);
    else if (const QScreen *sc = QGuiApplication::primaryScreen())
        move(sc->geometry().center() - QPoint(s.width() / 2, s.height() / 2));
}

void QuickLookPanel::showExternal(const KFileItemList &items)
{
    m_external = items;
    m_externalIndex = 0;
    if (items.isEmpty())
        closePanel();
    else
        showItem(items.first());
}

void QuickLookPanel::showItem(const KFileItem &item, bool animate)
{
    if (item.isNull())
        return;
    m_item = item;
    load();
    if (isOpen()) {
        update();
        return;
    }
    m_closing = false;
    m_anim.stop();
    show();
    raise();
    activateWindow();
    setFocus();
    if (animate) {
        m_anim.setStartValue(qMax<qreal>(m_t, 0.0));
        m_anim.setEndValue(1.0);
        m_anim.start();
    } else {
        m_t = 1;
        update();
    }
}

void QuickLookPanel::closePanel(bool animate)
{
    if (!isVisible())
        return;
    m_external.clear();
    if (!animate) {
        m_anim.stop();
        m_t = 0;
        hide();
        Q_EMIT closed();
        return;
    }
    m_closing = true;
    m_anim.stop();
    m_anim.setStartValue(m_t);
    m_anim.setEndValue(0.0);
    m_anim.start();
}

void QuickLookPanel::load()
{
    if (m_job)
        m_job->kill();
    m_image = {};
    m_lines.clear();
    m_thumb = {};
    const QSize area = maxArea();
    const QString path = m_item.localPath();
    const QString mime = m_item.mimetype();
    const qreal dpr = devicePixelRatioF();

    if (!path.isEmpty() && !m_item.isDir() && QImageReader::supportedMimeTypes().contains(mime.toLatin1())) {
        QImageReader reader(path);
        reader.setAutoTransform(true);
        const QImage img = reader.read();
        if (!img.isNull()) {
            const QSize box(area.width() - 2 * kPad, area.height() - 2 * kPad - kCaption);
            QSize logical = img.size();
            if (logical.width() > box.width() || logical.height() > box.height())
                logical.scale(box, Qt::KeepAspectRatio);
            m_image = img.scaled(logical * dpr, Qt::KeepAspectRatio, Qt::SmoothTransformation);
            m_image.setDevicePixelRatio(dpr);
            m_mode = Image;
            applySize(QSize(qMax(logical.width() + 2 * kPad, 320), qMax(logical.height() + 2 * kPad + kCaption, 200)));
            return;
        }
    }

    if (!path.isEmpty() && !m_item.isDir() && QMimeDatabase().mimeTypeForName(mime).inherits(QStringLiteral("text/plain"))) {
        QFile f(path);
        if (f.open(QIODevice::ReadOnly | QIODevice::Text)) {
            while (m_lines.size() < kTextLines && !f.atEnd()) {
                QString line = QString::fromUtf8(f.readLine(4096));
                if (line.endsWith(QLatin1Char('\n')))
                    line.chop(1);
                m_lines << line.replace(QLatin1Char('\t'), QStringLiteral("    ")).left(240);
            }
            QFont mono = QFontDatabase::systemFont(QFontDatabase::FixedFont);
            mono.setPixelSize(12);
            const int lh = QFontMetrics(mono).lineSpacing();
            m_mode = Text;
            applySize(QSize(qMin(area.width(), 760),
                            qMin(area.height(), int(qMax<qsizetype>(m_lines.size(), 8)) * lh + 2 * kPad + kCaption)));
            return;
        }
    }

    // Anything else: large KIO thumbnail when a thumbnailer exists, else the 256 px mimetype icon, plus file facts.
    m_mode = Info;
    m_thumb = QIcon::fromTheme(m_item.iconName(), QIcon::fromTheme(QStringLiteral("unknown"))).pixmap(QSize(kBig, kBig), dpr);
    if (!m_item.isDir()) {
        static const QStringList plugins = KIO::PreviewJob::availablePlugins();
        m_job = new KIO::PreviewJob(KFileItemList(QList<KFileItem>{m_item}), QSize(kBig, kBig), &plugins);
        m_job->setDevicePixelRatio(dpr);
        connect(m_job, &KIO::PreviewJob::gotPreview, this, [this](const KFileItem &it, const QPixmap &pix) {
            if (it.url() == m_item.url() && !pix.isNull()) {
                m_thumb = pix;
                update();
            }
        });
    }
    applySize(QSize(2 * kPad + kBig + 24 + 280, 2 * kPad + kBig + kCaption));
}

void QuickLookPanel::paintEvent(QPaintEvent *)
{
    QPainter p(this);
    p.setRenderHint(QPainter::Antialiasing);
    p.setRenderHint(QPainter::SmoothPixmapTransform);
    p.setOpacity(m_t);
    const QPointF c = QRectF(rect()).center();
    const qreal s = 0.9 + 0.1 * m_t;
    p.translate(c);
    p.scale(s, s);
    p.translate(-c);

    QPainterPath frame;
    frame.addRoundedRect(QRectF(rect()).adjusted(0.5, 0.5, -0.5, -0.5), 10, 10);
    p.fillPath(frame, kFill);
    p.setPen(QPen(kEdge, 1));
    p.drawPath(frame);
    p.setClipPath(frame);

    const QRect content = rect().adjusted(kPad, kPad, -kPad, -kPad - kCaption);
    QFont base = font();
    switch (m_mode) {
    case Image: {
        const QSizeF sz = QSizeF(m_image.size()) / m_image.devicePixelRatio();
        p.drawImage(QRectF(content.center().x() - sz.width() / 2, content.center().y() - sz.height() / 2, sz.width(), sz.height()), m_image);
        break;
    }
    case Text: {
        QFont mono = QFontDatabase::systemFont(QFontDatabase::FixedFont);
        mono.setPixelSize(12);
        p.setFont(mono);
        p.setPen(QColor(0xdd, 0xdd, 0xdd));
        const QFontMetrics fm(mono);
        int y = content.top() + fm.ascent();
        for (const QString &line : std::as_const(m_lines)) {
            if (y > content.bottom())
                break;
            p.drawText(content.left(), y, fm.elidedText(line, Qt::ElideRight, content.width()));
            y += fm.lineSpacing();
        }
        break;
    }
    case Info: {
        const QSizeF ts = QSizeF(m_thumb.size()) / m_thumb.devicePixelRatio();
        const QRectF box(content.left(), content.top(), kBig, kBig);
        p.drawPixmap(QRectF(box.center().x() - ts.width() / 2, box.center().y() - ts.height() / 2, ts.width(), ts.height()),
                     m_thumb, QRectF(m_thumb.rect()));
        const QRect text(content.left() + kBig + 24, content.top() + 40, content.width() - kBig - 24, kBig - 40);
        QFont title = base;
        title.setPixelSize(17);
        title.setWeight(QFont::DemiBold);
        p.setFont(title);
        p.setPen(Qt::white);
        p.drawText(text.left(), text.top(), QFontMetrics(title).elidedText(m_item.text(), Qt::ElideMiddle, text.width()));
        QFont small = base;
        small.setPixelSize(13);
        p.setFont(small);
        p.setPen(QColor(0xa8, 0xa8, 0xaa));
        const QFileInfo fi(m_item.localPath());
        const bool local = !m_item.localPath().isEmpty() && fi.exists();
        QStringList facts{m_item.mimeComment()};
        if (!m_item.isDir())
            facts << KIO::convertSize(local ? KIO::filesize_t(fi.size()) : m_item.size());
        const QDateTime mtime = local ? fi.lastModified() : m_item.time(KFileItem::ModificationTime);
        if (mtime.isValid())
            facts << QLocale().toString(mtime, QLocale::LongFormat);
        int y = text.top() + 30;
        for (const QString &f : std::as_const(facts)) {
            p.drawText(text.left(), y, QFontMetrics(small).elidedText(f, Qt::ElideRight, text.width()));
            y += 22;
        }
        break;
    }
    }

    QFont cap = base;
    cap.setPixelSize(12);
    p.setFont(cap);
    p.setPen(QColor(0x8e, 0x8e, 0x93));
    const QRect capRect(kPad, height() - kCaption - 4, width() - 2 * kPad, kCaption);
    p.drawText(capRect, Qt::AlignCenter, QFontMetrics(cap).elidedText(m_item.text(), Qt::ElideMiddle, capRect.width()));
}

void QuickLookPanel::keyPressEvent(QKeyEvent *e)
{
    switch (e->key()) {
    case Qt::Key_Space:
    case Qt::Key_Escape:
        closePanel();
        return;
    case Qt::Key_Left:
    case Qt::Key_Right:
    case Qt::Key_Up:
    case Qt::Key_Down:
        if (!m_external.isEmpty()) { // list handed over via D-Bus: cycle it here
            const int step = (e->key() == Qt::Key_Left || e->key() == Qt::Key_Up) ? -1 : 1;
            m_externalIndex = (m_externalIndex + step + m_external.size()) % m_external.size();
            showItem(m_external.at(m_externalIndex), false);
        } else {
            Q_EMIT navigate(e->key());
        }
        return;
    default:
        QWidget::keyPressEvent(e);
    }
}

void DesktopDBus::Preview(const QStringList &urls)
{
    KFileItemList items;
    for (const QString &u : urls) {
        const QUrl url = QUrl::fromUserInput(u, QDir::currentPath(), QUrl::AssumeLocalFile);
        if (url.isValid())
            items << KFileItem(url, KFileItem::NormalMimeTypeDetermination);
    }
    m_panel->showExternal(items);
}
