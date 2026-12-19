#include "imagestatus.h"

#include <QApplication>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDateTime>
#include <QDesktopServices>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QFileSystemWatcher>
#include <QHBoxLayout>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QLabel>
#include <QListWidget>
#include <QLocale>
#include <QMessageBox>
#include <QPainter>
#include <QProcess>
#include <QPushButton>
#include <QStandardPaths>
#include <QStyledItemDelegate>
#include <QTimer>
#include <QUrl>
#include <QVBoxLayout>

#include <cstdio>

// the one red of the dot (Mac's badge red); the same on the row, the page and the window icon
static const QColor DotRed(0xe0, 0x3a, 0x30);

static void paintDot(QPainter &p, const QRectF &r)
{
    p.setRenderHint(QPainter::Antialiasing);
    p.setPen(QPen(DotRed.darker(135), 1));
    p.setBrush(DotRed);
    p.drawEllipse(r.adjusted(0.5, 0.5, -0.5, -0.5));
}

static QLabel *dotLabel(int px, QWidget *parent)
{
    const qreal dpr = parent ? parent->devicePixelRatioF() : qApp->devicePixelRatio();
    QPixmap pm(QSize(px, px) * dpr);
    pm.setDevicePixelRatio(dpr);
    pm.fill(Qt::transparent);
    QPainter p(&pm);
    paintDot(p, QRectF(0, 0, px, px));
    p.end();
    auto *l = new QLabel(parent);
    l->setPixmap(pm);
    l->setAlignment(Qt::AlignHCenter | Qt::AlignBottom);
    l->setFixedSize(px, px + 4); // sits on the first text line's middle
    return l;
}

// the section list: rows draw as usual; a row with DotRole gets a red dot at its right end (like a Mac settings badge)
class DotDelegate : public QStyledItemDelegate
{
public:
    using QStyledItemDelegate::QStyledItemDelegate;
    void paint(QPainter *p, const QStyleOptionViewItem &opt, const QModelIndex &index) const override
    {
        QStyledItemDelegate::paint(p, opt, index);
        if (!index.data(ImageStatus::DotRole).toBool()) return;
        const qreal d = 9;
        p->save();
        paintDot(*p, QRectF(opt.rect.right() - 10 - d, opt.rect.center().y() - d / 2 + 0.5, d, d));
        p->restore();
    }
};

static QIcon badged(const QIcon &base)
{
    QIcon out;
    for (int s : {16, 22, 32, 48, 64, 128}) {
        QPixmap pm = base.pixmap(s);
        if (pm.isNull()) continue;
        QPainter p(&pm);
        const qreal d = s * 0.38;
        const QSizeF logical = pm.deviceIndependentSize();
        paintDot(p, QRectF(logical.width() - d, 0, d, d));
        p.end();
        out.addPixmap(pm);
    }
    return out;
}

static QLabel *wrapNote(const QString &text, QWidget *parent = nullptr)
{
    auto *l = new QLabel(text, parent);
    l->setWordWrap(true);
    l->setForegroundRole(QPalette::PlaceholderText);
    return l;
}

static QLabel *boldLabel(const QString &text, qreal scale, QWidget *parent = nullptr)
{
    auto *l = new QLabel(text, parent);
    QFont f = l->font();
    f.setBold(true);
    if (f.pointSizeF() > 0) f.setPointSizeF(f.pointSizeF() * scale);
    l->setFont(f);
    return l;
}

QString ImageStatus::statusFile()
{
    QString state = qEnvironmentVariable("XDG_STATE_HOME");
    if (state.isEmpty()) state = QDir::homePath() + QStringLiteral("/.local/state");
    return state + QStringLiteral("/skeuopear/ci-status");
}

QString ImageStatus::program() const
{
    const QString stub = qEnvironmentVariable("SKEUOPEAR_RPMOSTREE");
    return stub.isEmpty() ? QStringLiteral("rpm-ostree") : stub;
}

ImageStatus::ImageStatus(QVBoxLayout *body, QListWidgetItem *row, QWidget *window)
    : QObject(window)
    , m_row(row)
    , m_window(window)
{
    if (auto *list = row->listWidget()) list->setItemDelegate(new DotDelegate(list));

    // what the page said before FEAT2: the heading + the revision
    QString rev;
    QFile f(QStringLiteral("/usr/share/skeuopear/revision"));
    if (f.open(QIODevice::ReadOnly)) rev = QString::fromUtf8(f.readAll()).section(QLatin1Char('='), 1).trimmed();
    m_title = boldLabel(tr("Skeuopear is up to date"), 1.05);
    body->addWidget(m_title);
    m_revision = wrapNote(rev.isEmpty() ? tr("This system was not installed from a Skeuopear image.")
                                        : tr("Running the image built from revision %1.").arg(rev.left(7)));
    body->addWidget(m_revision);

    // the failure notice (hidden unless ci-status says failing)
    m_failBox = new QWidget;
    m_failBox->setObjectName(QStringLiteral("failNotice"));
    auto *fh = new QHBoxLayout(m_failBox);
    fh->setContentsMargins(0, 0, 0, 0);
    fh->setSpacing(10);
    auto *dot = dotLabel(11, m_failBox);
    fh->addWidget(dot, 0, Qt::AlignTop);
    m_failText = new QLabel(m_failBox);
    m_failText->setWordWrap(true);
    m_failText->setTextFormat(Qt::RichText);
    m_failText->setTextInteractionFlags(Qt::LinksAccessibleByMouse | Qt::LinksAccessibleByKeyboard);
    connect(m_failText, &QLabel::linkActivated, this, [this] {
        if (!m_url.isEmpty()) QDesktopServices::openUrl(QUrl(m_url));
    });
    fh->addWidget(m_failText, 1);
    body->addWidget(m_failBox);

    // "Use the Previous Image…"
    body->addSpacing(10);
    body->addWidget(boldLabel(tr("Previous image"), 1.05));
    m_prevText = wrapNote(tr("Looking for the previous image…"));
    m_prevText->setObjectName(QStringLiteral("prevText"));
    body->addWidget(m_prevText);
    auto *buttons = new QHBoxLayout;
    buttons->setSpacing(10);
    m_prev = new QPushButton(tr("Use the Previous Image…"));
    m_prev->setObjectName(QStringLiteral("usePrevious"));
    m_prev->setEnabled(false);
    connect(m_prev, &QPushButton::clicked, this, [this] { usePrevious(true); });
    buttons->addWidget(m_prev);
    m_restart = new QPushButton(tr("Restart…"));
    m_restart->setObjectName(QStringLiteral("restart"));
    m_restart->hide();
    connect(m_restart, &QPushButton::clicked, this, &ImageStatus::restart);
    buttons->addWidget(m_restart);
    buttons->addStretch(1);
    body->addLayout(buttons);

    // live: ci-watch rewrites the file by rename, so watch its folder (made if missing: a fresh account has none yet)
    const QString file = statusFile();
    QDir().mkpath(QFileInfo(file).path());
    m_watch = new QFileSystemWatcher(this);
    m_watch->addPath(QFileInfo(file).path());
    auto *again = new QTimer(this);
    again->setSingleShot(true);
    again->setInterval(150);
    connect(again, &QTimer::timeout, this, &ImageStatus::readFailure);
    connect(m_watch, &QFileSystemWatcher::directoryChanged, again, qOverload<>(&QTimer::start));
    readFailure();
    readDeployments();
}

void ImageStatus::readFailure()
{
    QString status, checked;
    QFile f(statusFile());
    if (f.open(QIODevice::ReadOnly)) {
        for (const QByteArray &line : f.readAll().split('\n')) {
            const int eq = line.indexOf('=');
            if (eq < 0) continue;
            const QByteArray k = line.left(eq);
            const QString v = QString::fromUtf8(line.mid(eq + 1)).trimmed();
            if (k == "status") status = v;
            else if (k == "checked") checked = v;
            else if (k == "url") m_url = v;
        }
    }
    const bool failing = status == QLatin1String("failing");
    const QDateTime when = QDateTime::fromString(checked, Qt::ISODate);
    const QString whenText = when.isValid() ? QLocale().toString(when.toLocalTime(), QLocale::ShortFormat) : QString();
    m_failText->setText(
        tr("The newest Skeuopear image could not be built%1. This Mac keeps the image it runs now and nothing needs doing; "
           "updates come again once a build works.")
            .arg(whenText.isEmpty() ? QString() : tr(" (checked %1)").arg(whenText))
        + (m_url.isEmpty() ? QString()
                           : QStringLiteral(" <a href=\"build\" style=\"text-decoration:none\">%1</a>").arg(tr("Show the build…"))));
    m_failBox->setVisible(failing);
    m_title->setText(failing ? tr("The newest image failed") : tr("Skeuopear is up to date"));
    if (failing == m_failing && m_row->data(DotRole).isValid()) return;
    m_failing = failing;
    m_row->setData(DotRole, failing);
    m_row->setData(Qt::AccessibleDescriptionRole, failing ? tr("The newest image failed") : QString());
    static const QIcon plain = qApp->windowIcon();
    m_window->setWindowIcon(failing ? badged(plain) : plain);
    if (qEnvironmentVariableIsSet("SKEUOPEAR_FEATURES_DUMP")) {
        printf("features-status %s\n", failing ? "failing" : "ok");
        fflush(stdout);
    }
}

void ImageStatus::readDeployments()
{
    auto *p = new QProcess(this);
    connect(p, &QProcess::finished, this, [this, p](int code, QProcess::ExitStatus st) {
        p->deleteLater();
        if (m_done) return;
        const QJsonArray deps = QJsonDocument::fromJson(p->readAllStandardOutput()).object().value(QStringLiteral("deployments")).toArray();
        if (st != QProcess::NormalExit || code != 0 || deps.isEmpty()) {
            m_prevText->setText(tr("This system was not installed from a Skeuopear image, so there is no previous image to go back to."));
            return;
        }
        int booted = -1;
        for (int i = 0; i < deps.size(); ++i)
            if (deps[i].toObject().value(QStringLiteral("booted")).toBool()) booted = i;
        auto describe = [](const QJsonObject &d) {
            const QString version = d.value(QStringLiteral("version")).toString();
            const qint64 ts = d.value(QStringLiteral("timestamp")).toInteger();
            const QString date = ts > 0 ? QLocale().toString(QDateTime::fromSecsSinceEpoch(ts).date(), QStringLiteral("MMMM d, yyyy")) : QString();
            if (!version.isEmpty() && !date.isEmpty()) return tr("%1, built %2").arg(version, date);
            if (!version.isEmpty()) return version;
            if (!date.isEmpty()) return tr("built %1").arg(date);
            return d.value(QStringLiteral("checksum")).toString().left(7);
        };
        // rpm-ostree rollback makes the next deployment after the default one the default: with an update waiting for
        // the restart (booted is not first) that is the image running now, so the waiting update is set aside
        if (booted > 0) {
            m_target = describe(deps[booted].toObject());
            m_prevText->setText(tr("An update is waiting for the next restart (%1). Using the previous image sets it aside: "
                                   "this Mac keeps the image it runs now (%2). Your files and settings stay as they are.")
                                    .arg(describe(deps[0].toObject()), m_target));
            m_prev->setEnabled(true);
        } else if (booted == 0 && deps.size() > 1) {
            m_target = describe(deps[1].toObject());
            m_prevText->setText(tr("If this image gives trouble, your Mac can go back to the one it used before (%1). "
                                   "Your files and settings stay as they are.")
                                    .arg(m_target));
            m_prev->setEnabled(true);
        } else {
            m_prevText->setText(tr("There is no previous image on this Mac yet: it keeps one after its first update."));
        }
    });
    connect(p, &QProcess::errorOccurred, this, [this, p](QProcess::ProcessError e) {
        if (e != QProcess::FailedToStart) return;
        p->deleteLater();
        m_prevText->setText(tr("This system was not installed from a Skeuopear image, so there is no previous image to go back to."));
    });
    if (qEnvironmentVariableIsSet("SKEUOPEAR_FEATURES_TEST_ROLLBACK"))
        connect(p, &QProcess::finished, this, [this] { usePrevious(false); }, Qt::QueuedConnection);
    p->start(program(), {QStringLiteral("status"), QStringLiteral("--json")});
}

void ImageStatus::usePrevious(bool ask)
{
    if (!m_prev->isEnabled()) return;
    if (ask) {
        QMessageBox box(QMessageBox::Question, tr("Use the previous image?"),
                        tr("Your Mac will start with the previous image (%1) the next time it restarts.").arg(m_target),
                        QMessageBox::Cancel, m_window);
        box.setInformativeText(tr("Your files and settings stay as they are. You can go back to this image the same way."));
        auto *yes = box.addButton(tr("Use Previous Image"), QMessageBox::AcceptRole);
        box.setDefaultButton(yes); // Mac: the action is the default (Return), Esc cancels; reversible, nothing before a restart
        box.setEscapeButton(QMessageBox::Cancel);
        box.exec();
        if (box.clickedButton() != yes) return;
    }
    m_prev->setEnabled(false);
    m_prevText->setText(tr("Setting up the previous image…"));
    auto *p = new QProcess(this);
    p->setProcessChannelMode(QProcess::MergedChannels);
    connect(p, &QProcess::finished, this, [this, p](int code, QProcess::ExitStatus st) {
        p->deleteLater();
        const QString out = QString::fromUtf8(p->readAll()).trimmed();
        if (st == QProcess::NormalExit && code == 0) {
            m_done = true;
            m_prevText->setText(tr("Done. Your Mac starts with the previous image (%1) the next time it restarts.").arg(m_target));
            m_restart->show();
        } else {
            m_prev->setEnabled(true);
            m_prevText->setText(tr("The previous image could not be set up: %1").arg(out.section(QLatin1Char('\n'), -1)));
        }
        if (qEnvironmentVariableIsSet("SKEUOPEAR_FEATURES_DUMP") || qEnvironmentVariableIsSet("SKEUOPEAR_FEATURES_TEST_ROLLBACK")) {
            printf("features-rollback %s\n", m_done ? "ok" : "failed");
            fflush(stdout);
        }
    });
    connect(p, &QProcess::errorOccurred, this, [this, p](QProcess::ProcessError e) {
        if (e != QProcess::FailedToStart) return;
        p->deleteLater();
        m_prev->setEnabled(true);
        m_prevText->setText(tr("The previous image could not be set up: rpm-ostree is missing."));
    });
    p->start(program(), {QStringLiteral("rollback")});
}

// the restart is his click: KDE's own prompt (the same as Restart… in the Apple menu), never a direct reboot
void ImageStatus::restart()
{
    QDBusConnection::sessionBus().send(QDBusMessage::createMethodCall(
        QStringLiteral("org.kde.LogoutPrompt"), QStringLiteral("/LogoutPrompt"), QStringLiteral("org.kde.LogoutPrompt"),
        QStringLiteral("promptReboot")));
}
