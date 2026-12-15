#include "folderwatch.h"
#include "dockwindow.h"

#include <KConfigGroup>
#include <KIO/CopyJob>
#include <KIO/OpenUrlJob>
#include <KSharedConfig>
#include <QActionGroup>
#include <QDir>
#include <QFileInfo>
#include <QMenu>
#include <QMimeDatabase>
#include <QProcess>
#include <QStandardPaths>
#include <QUrl>

FolderWatch::FolderWatch(QObject *parent)
    : QAbstractListModel(parent)
{
    // a download lands as several quick changes (.part, rename): one rescan after they settle
    m_settle.setSingleShot(true);
    m_settle.setInterval(250);
    connect(&m_settle, &QTimer::timeout, this, &FolderWatch::rescan);
    connect(&m_watch, &QFileSystemWatcher::directoryChanged, this, [this] { m_settle.start(); });
    connect(this, &FolderWatch::limitChanged, this, &FolderWatch::rescan);
}

QString FolderWatch::standardPath(const QString &which)
{
    if (which == QLatin1String("downloads")) return QStandardPaths::writableLocation(QStandardPaths::DownloadLocation);
    if (which == QLatin1String("trash"))
        return QStandardPaths::writableLocation(QStandardPaths::GenericDataLocation) + QStringLiteral("/Trash/files");
    return {};
}

void FolderWatch::setPath(const QString &p)
{
    if (p == m_path) return;
    if (!m_watch.directories().isEmpty()) m_watch.removePaths(m_watch.directories());
    m_path = p;
    QDir().mkpath(p); // the Trash's files folder exists only once something was trashed
    m_watch.addPath(p);
    Q_EMIT pathChanged();
    rescan();
}

QString FolderWatch::url() const
{
    if (m_path == standardPath(QStringLiteral("trash"))) return QStringLiteral("trash:/");
    return QUrl::fromLocalFile(m_path).toString();
}

QString FolderWatch::title() const
{
    return QFileInfo(m_path).fileName();
}

void FolderWatch::rescan()
{
    static const QMimeDatabase mimes;
    QList<Item> items;
    const QFileInfoList list = QDir(m_path).entryInfoList(QDir::AllEntries | QDir::NoDotAndDotDot | QDir::Hidden | QDir::System);
    for (const QFileInfo &fi : list) {
        const QString n = fi.fileName();
        // unfinished downloads and lock files are not "downloaded" yet
        if (n.endsWith(QLatin1String(".part")) || n.endsWith(QLatin1String(".crdownload")) || n.endsWith(QLatin1String(".download"))
            || n.startsWith(QLatin1String(".~lock")) || (n.startsWith(QLatin1Char('.')) && m_limit > 0)) {
            continue;
        }
        Item it;
        it.name = n;
        it.path = fi.absoluteFilePath();
        it.dir = fi.isDir();
        // "Date Added", as the Mac sorts its Downloads stack: the change time is set when the file arrives (move, rename)
        it.added = fi.metadataChangeTime();
        const QMimeType mt = mimes.mimeTypeForFile(fi, QMimeDatabase::MatchExtension);
        it.icon = it.dir ? QStringLiteral("folder") : mt.iconName();
        it.image = !it.dir && mt.name().startsWith(QLatin1String("image/"))
                   && !mt.name().contains(QLatin1String("svg")) && fi.size() < 64 * 1024 * 1024;
        items << it;
    }
    std::sort(items.begin(), items.end(), [](const Item &a, const Item &b) { return a.added > b.added; });
    if (m_limit > 0 && items.size() > m_limit) items = items.mid(0, m_limit);
    const bool countChange = items.size() != m_items.size();
    beginResetModel();
    m_items = items;
    endResetModel();
    ++m_revision;
    Q_EMIT revisionChanged();
    if (countChange) Q_EMIT countChanged();
}

QVariantMap FolderWatch::get(int row) const
{
    if (row < 0 || row >= m_items.size()) return {};
    const Item &it = m_items[row];
    return {{QStringLiteral("name"), it.name}, {QStringLiteral("path"), it.path}, {QStringLiteral("iconName"), it.icon},
            {QStringLiteral("isImage"), it.image}, {QStringLiteral("isDir"), it.dir}};
}

int FolderWatch::rowCount(const QModelIndex &parent) const
{
    return parent.isValid() ? 0 : m_items.size();
}

QHash<int, QByteArray> FolderWatch::roleNames() const
{
    return {{NameRole, "name"}, {PathRole, "path"}, {UrlRole, "url"}, {IconRole, "iconName"}, {IsImageRole, "isImage"}, {IsDirRole, "isDir"}};
}

QVariant FolderWatch::data(const QModelIndex &index, int role) const
{
    if (index.row() < 0 || index.row() >= m_items.size()) return {};
    const Item &it = m_items[index.row()];
    switch (role) {
    case NameRole: return it.name;
    case PathRole: return it.path;
    case UrlRole: return QUrl::fromLocalFile(it.path).toString();
    case IconRole: return it.icon;
    case IsImageRole: return it.image;
    case IsDirRole: return it.dir;
    }
    return {};
}

void FolderWatch::open(int row)
{
    if (row < 0 || row >= m_items.size()) return;
    auto *job = new KIO::OpenUrlJob(QUrl::fromLocalFile(m_items[row].path));
    job->setRunExecutables(false);
    job->start();
}

void FolderWatch::openFolder()
{
    auto *job = new KIO::OpenUrlJob(QUrl(url()), QStringLiteral("inode/directory"));
    job->start();
}

void FolderWatch::moveToTrash(const QVariantList &urls)
{
    QList<QUrl> list;
    for (const QVariant &v : urls) {
        const QUrl u(v.toString());
        if (u.isValid() && u.scheme() != QLatin1String("trash")) list << u;
    }
    if (!list.isEmpty()) KIO::trash(list)->start();
}

void FolderWatch::showTrashMenu(int x, int y)
{
    auto *menu = new QMenu;
    menu->setAttribute(Qt::WA_DeleteOnClose);
    menu->addAction(tr("Open"), this, &FolderWatch::openFolder);
    QAction *empty = menu->addAction(tr("Empty Trash"), this, [] {
        // the same question the Finder asks; kdialog draws it in the system style
        QProcess::startDetached(QStringLiteral("sh"), {QStringLiteral("-c"),
            QStringLiteral("kdialog --title 'Empty Trash' --warningcontinuecancel "
                           "'Are you sure you want to permanently erase the items in the Trash?\n\nYou can’t undo this action.' "
                           "--continue-label 'Empty Trash' && ktrash6 --empty")});
    });
    empty->setEnabled(!m_items.isEmpty());
    DockWindow::instance()->popupMenu(menu, QPoint(x, y));
}

void FolderWatch::showStackMenu(int x, int y)
{
    auto *menu = new QMenu;
    menu->setAttribute(Qt::WA_DeleteOnClose);
    KConfigGroup g = KSharedConfig::openConfig(QStringLiteral("macdockrc"))->group(QStringLiteral("Downloads"));
    QMenu *display = menu->addMenu(tr("Display as"));
    auto *group = new QActionGroup(menu);
    const QString current = g.readEntry("displayAs", QStringLiteral("stack"));
    for (const auto &[key, label] : {std::pair{QStringLiteral("folder"), tr("Folder")}, std::pair{QStringLiteral("stack"), tr("Stack")}}) {
        QAction *a = display->addAction(label);
        a->setCheckable(true);
        a->setChecked(current == key);
        group->addAction(a);
        connect(a, &QAction::triggered, this, [this, key] {
            KConfigGroup g = KSharedConfig::openConfig(QStringLiteral("macdockrc"))->group(QStringLiteral("Downloads"));
            g.writeEntry("displayAs", key);
            g.sync();
            Q_EMIT stackDisplayChanged();
        });
    }
    menu->addSeparator();
    menu->addAction(tr("Open \"%1\"").arg(title()), this, &FolderWatch::openFolder);
    DockWindow::instance()->popupMenu(menu, QPoint(x, y));
}

QString FolderWatch::displayAs() const
{
    return KSharedConfig::openConfig(QStringLiteral("macdockrc"))->group(QStringLiteral("Downloads")).readEntry("displayAs", QStringLiteral("stack"));
}

