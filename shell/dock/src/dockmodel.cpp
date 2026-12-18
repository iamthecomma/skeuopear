#include "dockmodel.h"
#include "skinoverlay.h"
#include "dockwindow.h"

#include <KConfig>
#include <KConfigGroup>
#include <KIO/ApplicationLauncherJob>
#include <KService>
#include <KSharedConfig>
#include <QAction>
#include <QActionGroup>
#include <QDebug>
#include <QMenu>
#include <QSocketNotifier>
#include <QUrl>

#include <sys/syscall.h>
#include <unistd.h>

namespace {
// a launch whose app never shows a window stops breathing after this, with a notice (the user, 2026-11-25: slow
// apps must not look failed, so the light keeps going while the process lives; this is only the outer bound)
constexpr int OwnLaunchLimitMs = 120 * 1000;
// a launch announced by someone else (Launchpad, KRunner): we cannot see its process
constexpr int OtherLaunchLimitMs = 60 * 1000;
// after our launched process ends, a window may still come from the instance it handed over to
constexpr int HandOverGraceMs = 4000;
constexpr int NoticeMs = 7000;
const QString LaunchpadId = QStringLiteral("org.skeuopear.launchpad");

KSharedConfig::Ptr dockConfig()
{
    return KSharedConfig::openConfig(QStringLiteral("macdockrc"));
}
}

DockModel::DockModel(WindowTracker *tracker, DockWindow *dockWindow, QObject *parent)
    : QAbstractListModel(parent)
    , m_tracker(tracker)
    , m_dockWindow(dockWindow)
{
    loadLaunchers();
    connect(m_tracker, &WindowTracker::windowAdded, this, &DockModel::windowAdded);
    connect(m_tracker, &WindowTracker::windowChanged, this, &DockModel::windowChanged);
    connect(m_tracker, &WindowTracker::windowRemoved, this, &DockModel::windowRemoved);
    connect(m_tracker, &WindowTracker::launchStarted, this, [this](const QString &appId, quintptr token) {
        const QString id = m_resolver.desktopIdFor(appId, {}, 0);
        if (id.isEmpty() || id == LaunchpadId) return;
        DockEntry *e = m_entries.value(rowOf(id));
        if (!e) {
            auto service = AppResolver::serviceFor(id);
            if (!service) return;
            e = makeEntry(id, service);
            insertEntry(e, m_entries.size());
        }
        m_feedbackEntry.insert(token, id);
        e->feedback.insert(token);
        if (!e->launching) startLaunch(e, false);
    });
    connect(m_tracker, &WindowTracker::launchFinished, this, [this](quintptr token) {
        // KWin is done announcing; the light still waits for the window (or the time limit)
        const QString id = m_feedbackEntry.take(token);
        if (DockEntry *e = m_entries.value(rowOf(id))) e->feedback.remove(token);
    });
}

DockModel::~DockModel()
{
    for (DockEntry *e : std::as_const(m_entries)) {
        if (e->pidfd >= 0) ::close(e->pidfd);
        delete e;
    }
}

// ---- model ----------------------------------------------------------------------------------------------------

int DockModel::rowCount(const QModelIndex &parent) const
{
    return parent.isValid() ? 0 : m_entries.size();
}

QHash<int, QByteArray> DockModel::roleNames() const
{
    return {
        {IdRole, "appId"}, {NameRole, "name"}, {IconRole, "iconName"}, {PinnedRole, "pinned"},
        {RunningRole, "running"}, {ActiveRole, "active"}, {LaunchingRole, "launching"},
        {LeavingRole, "leaving"}, {NoticeRole, "notice"}, {WindowCountRole, "windowCount"},
        {IsLaunchpadRole, "isLaunchpad"},
    };
}

QVariant DockModel::data(const QModelIndex &index, int role) const
{
    const DockEntry *e = m_entries.value(index.row());
    if (!e) return {};
    switch (role) {
    case IdRole: return e->id;
    case NameRole: return e->name;
    case IconRole: return e->icon;
    case PinnedRole: return e->pinned;
    case RunningRole: return !visibleWindows(e).isEmpty();
    case ActiveRole: {
        for (const auto &w : e->windows)
            if (w && w->isActive()) return true;
        return false;
    }
    case LaunchingRole: return e->launching;
    case LeavingRole: return e->leaving;
    case NoticeRole: return e->notice;
    case WindowCountRole: return visibleWindows(e).size();
    case IsLaunchpadRole: return isLaunchpad(e);
    }
    return {};
}

int DockModel::rowOf(const QString &id) const
{
    for (int i = 0; i < m_entries.size(); ++i)
        if (m_entries[i]->id == id) return i;
    return -1;
}

int DockModel::rowOf(const DockEntry *e) const
{
    return m_entries.indexOf(const_cast<DockEntry *>(e));
}

bool DockModel::isLaunchpad(const DockEntry *e) const
{
    return e->id == LaunchpadId;
}

void DockModel::changed(DockEntry *e, const QList<int> &roles)
{
    const int row = rowOf(e);
    if (row < 0) return;
    Q_EMIT dataChanged(index(row), index(row), roles);
}

QList<PlasmaWindow *> DockModel::visibleWindows(const DockEntry *e) const
{
    QList<PlasmaWindow *> out;
    for (const auto &w : e->windows)
        if (w && !w->gone && !w->skipsTaskbar()) out << w;
    return out;
}

DockEntry *DockModel::makeEntry(const QString &id, const KService::Ptr &service)
{
    auto *e = new DockEntry;
    e->id = id;
    e->service = service;
    if (service) {
        e->name = service->name();
        e->icon = service->icon();
    }
    if (e->icon.isEmpty()) e->icon = QStringLiteral("application-x-executable");
    if (e->name.isEmpty()) e->name = id;
    return e;
}

void DockModel::insertEntry(DockEntry *e, int row)
{
    row = qBound(0, row, int(m_entries.size()));
    beginInsertRows({}, row, row);
    m_entries.insert(row, e);
    endInsertRows();
    Q_EMIT countChanged();
}

// ---- launchers (pinned places) --------------------------------------------------------------------------------

QStringList DockModel::importFromPlasma()
{
    // the launchers of the Task Manager in the Dock panel (the panel on the left edge), once, on the first start
    KConfig rc(QStringLiteral("plasma-org.kde.plasma.desktop-appletsrc"), KConfig::SimpleConfig);
    KConfigGroup containments(&rc, QStringLiteral("Containments"));
    QStringList out;
    bool launchpadFirst = false;
    const QHash<QString, QString> renamed = SkinOverlays::renamedIds();
    for (const QString &c : containments.groupList()) {
        KConfigGroup cg(&containments, c);
        if (cg.readEntry("plugin") != QLatin1String("org.kde.panel") || cg.readEntry("location", 0) != 5) continue;
        KConfigGroup applets(&cg, QStringLiteral("Applets"));
        for (const QString &a : applets.groupList()) {
            KConfigGroup ag(&applets, a);
            const QString plugin = ag.readEntry("plugin");
            if (plugin == LaunchpadId || renamed.value(plugin) == LaunchpadId) launchpadFirst = true;
            if (plugin != QLatin1String("org.kde.plasma.icontasks") && plugin != QLatin1String("org.kde.plasma.taskmanager")) continue;
            const QStringList launchers = KConfigGroup(&ag, QStringLiteral("Configuration")).group(QStringLiteral("General")).readEntry("launchers", QStringList());
            for (const QString &l : launchers) {
                const QString id = AppResolver::idOf(AppResolver::serviceFor(l));
                if (!id.isEmpty() && !out.contains(id)) out << id;
            }
        }
    }
    if (launchpadFirst && KService::serviceByDesktopName(LaunchpadId)) out.prepend(LaunchpadId);
    if (out.isEmpty()) {
        out = {LaunchpadId, QStringLiteral("org.kde.dolphin"), QStringLiteral("org.kde.konsole"), QStringLiteral("systemsettings")};
    }
    return out;
}

void DockModel::loadLaunchers()
{
    KConfigGroup g = dockConfig()->group(QStringLiteral("General"));
    QStringList ids = g.readEntry("launchers", QStringList());
    if (!g.hasKey("launchers")) {
        ids = importFromPlasma();
        g.writeEntry("launchers", ids);
        g.writeEntry("importedFrom", QStringLiteral("plasma-org.kde.plasma.desktop-appletsrc"));
        g.sync();
        qInfo() << "macdock: imported" << ids.size() << "launchers from the Plasma Dock";
    }
    // places saved under an id a skin folder renamed (an older install's Launchpad): the new id, saved once
    if (const QStringList now = SkinOverlays::renamed(ids); now != ids) {
        qInfo() << "macdock: renamed launchers" << ids << "->" << now;
        ids = now;
        g.writeEntry("launchers", ids);
        g.sync();
    }
    // places saved as an installed app's .desktop path (an older Dock's drop): its menu id, saved once, duplicates merged
    // (KEEP1b: such a place never met its app's windows -> a second icon, e.g. Firefox)
    {
        QStringList now;
        for (const QString &id : std::as_const(ids)) {
            const QString c = AppResolver::canonicalId(id);
            if (!now.contains(c)) now << c;
        }
        if (now != ids) {
            qInfo() << "macdock: launcher ids made canonical" << ids << "->" << now;
            ids = now;
            g.writeEntry("launchers", ids);
            g.sync();
        }
    }
    beginResetModel();
    for (const QString &id : std::as_const(ids)) {
        auto service = AppResolver::serviceFor(id);
        if (!service) {
            qInfo() << "macdock: launcher" << id << "is not installed, skipped (kept in the config)";
            continue;
        }
        DockEntry *e = makeEntry(id, service);
        e->pinned = true;
        m_entries << e;
    }
    endResetModel();
    Q_EMIT countChanged();
}

void DockModel::saveLaunchers()
{
    KConfigGroup g = dockConfig()->group(QStringLiteral("General"));
    // keep launchers of apps not installed right now (a Flatpak being updated) in their place
    const QStringList before = g.readEntry("launchers", QStringList());
    QStringList ids;
    for (const DockEntry *e : std::as_const(m_entries))
        if (e->pinned) ids << e->id;
    for (int i = 0; i < before.size(); ++i) {
        const QString &old = before[i];
        if (ids.contains(old) || AppResolver::serviceFor(old)) continue; // present, or removed by the user
        ids.insert(qMin(i, int(ids.size())), old);
    }
    g.writeEntry("launchers", ids);
    g.sync();
    Q_EMIT pinnedChanged(pinnedIds());
}

QStringList DockModel::pinnedIds() const
{
    QStringList ids;
    for (const DockEntry *e : std::as_const(m_entries))
        if (e->pinned) ids << e->id;
    return ids;
}

void DockModel::setPinned(DockEntry *e, bool pinned)
{
    if (e->pinned == pinned) return;
    e->pinned = pinned;
    if (pinned) {
        // to the end of the pinned places (where an unpinned app already sits, next to them)
        int lastPinned = -1;
        for (int i = 0; i < m_entries.size(); ++i)
            if (m_entries[i]->pinned && m_entries[i] != e) lastPinned = i;
        const int from = rowOf(e);
        const int to = lastPinned + 1 > from ? lastPinned : lastPinned + 1;
        if (from != to && beginMoveRows({}, from, from, {}, to > from ? to + 1 : to)) {
            m_entries.move(from, to);
            endMoveRows();
        }
    }
    changed(e, {PinnedRole});
    saveLaunchers();
    if (!pinned) maybeLeave(e);
}

void DockModel::move(int from, int to)
{
    if (from == to || from < 0 || to < 0 || from >= m_entries.size() || to >= m_entries.size()) return;
    if (!m_entries[from]->pinned) return;
    // pinned places stay together, before the running ones
    int lastPinned = 0;
    for (int i = 0; i < m_entries.size(); ++i)
        if (m_entries[i]->pinned) lastPinned = i;
    to = qMin(to, lastPinned);
    if (from == to) return;
    if (!beginMoveRows({}, from, from, {}, to > from ? to + 1 : to)) return;
    m_entries.move(from, to);
    endMoveRows();
    saveLaunchers();
}

// ---- windows --------------------------------------------------------------------------------------------------

DockEntry *DockModel::entryFor(PlasmaWindow *w, bool create)
{
    // a window started by a launch we follow belongs to that place, whatever its app id says
    for (DockEntry *e : std::as_const(m_entries)) {
        if (e->launching && w->pid && e->pids.contains(qint64(w->pid))) return e;
    }
    QString id = m_resolver.desktopIdFor(w->appId, w->resourceName, w->pid);
    KService::Ptr service;
    if (!id.isEmpty()) service = AppResolver::serviceFor(id);
    if (id.isEmpty()) id = QStringLiteral("window:") + (w->appId.isEmpty() ? w->resourceName : w->appId);
    if (DockEntry *e = m_entries.value(rowOf(id))) return e;
    if (!create) return nullptr;
    DockEntry *e = makeEntry(id, service);
    if (!service) {
        e->name = w->title.isEmpty() ? w->appId : w->title;
        e->icon = !w->themedIcon.isEmpty() ? w->themedIcon : (w->appId.isEmpty() ? QStringLiteral("application-x-executable") : w->appId.toLower());
    }
    insertEntry(e, m_entries.size());
    return e;
}

void DockModel::windowAdded(PlasmaWindow *w)
{
    if (w->appId == QLatin1String("macdock")) return; // our own surface is a layer, but be safe
    DockEntry *e = entryFor(w, !w->skipsTaskbar());
    if (!e) {
        // a window that stays out of the Dock (skip taskbar) still ends its app's launch
        for (DockEntry *x : std::as_const(m_entries)) {
            const QString id = m_resolver.desktopIdFor(w->appId, w->resourceName, w->pid);
            if (x->launching && x->id == id) endLaunch(x);
        }
        return;
    }
    e->windows << w;
    m_windowEntry.insert(w, e);
    if (e->leaving) {
        e->leaving = false;
        changed(e, {LeavingRole});
    }
    if (e->launching) endLaunch(e);
    if (!e->iconRect.isEmpty()) w->setMinimizeTarget(m_dockWindow->surface(), e->iconRect);
    changed(e, {RunningRole, ActiveRole, WindowCountRole});
}

void DockModel::windowChanged(PlasmaWindow *w)
{
    DockEntry *e = m_windowEntry.value(w);
    if (!e) {
        if (!w->skipsTaskbar()) windowAdded(w); // came out of skip-taskbar
        return;
    }
    // an app id set after the window appeared (Electron, some Qt apps) can move it to another place
    const QString id = m_resolver.desktopIdFor(w->appId, w->resourceName, w->pid);
    if (!id.isEmpty() && id != e->id && !e->pids.contains(qint64(w->pid))) {
        dropWindow(w);
        windowAdded(w);
        return;
    }
    if (w->skipsTaskbar()) {
        dropWindow(w);
        return;
    }
    changed(e, {RunningRole, ActiveRole, WindowCountRole});
}

void DockModel::windowRemoved(PlasmaWindow *w)
{
    dropWindow(w);
}

void DockModel::dropWindow(PlasmaWindow *w)
{
    DockEntry *e = m_windowEntry.take(w);
    if (!e) return;
    e->windows.removeAll(w);
    e->windows.removeAll(nullptr);
    changed(e, {RunningRole, ActiveRole, WindowCountRole});
    maybeLeave(e);
}

void DockModel::maybeLeave(DockEntry *e)
{
    if (e->pinned || e->launching || !visibleWindows(e).isEmpty() || e->leaving) return;
    e->leaving = true;
    changed(e, {LeavingRole});
}

void DockModel::finishLeave(const QString &id)
{
    const int row = rowOf(id);
    if (row < 0) return;
    DockEntry *e = m_entries[row];
    if (!e->leaving) return; // came back meanwhile
    beginRemoveRows({}, row, row);
    m_entries.removeAt(row);
    endRemoveRows();
    for (auto it = m_windowEntry.begin(); it != m_windowEntry.end();) {
        if (it.value() == e) it = m_windowEntry.erase(it); else ++it;
    }
    if (e->pidfd >= 0) ::close(e->pidfd);
    delete e->exitWatch;
    delete e->launchTimer;
    delete e->noticeTimer;
    delete e;
    Q_EMIT countChanged();
}

void DockModel::setIconRect(int row, int x, int y, int w, int h)
{
    DockEntry *e = m_entries.value(row);
    if (!e) return;
    e->iconRect = QRect(x, y, w, h);
    for (const auto &win : e->windows)
        if (win) win->setMinimizeTarget(m_dockWindow->surface(), e->iconRect);
}

// ---- launching ------------------------------------------------------------------------------------------------

void DockModel::startLaunch(DockEntry *e, bool own)
{
    e->launching = true;
    e->ownLaunch = own;
    e->pids.clear();
    if (!e->launchTimer) {
        e->launchTimer = new QTimer(this);
        e->launchTimer->setSingleShot(true);
        connect(e->launchTimer, &QTimer::timeout, this, [this, e] {
            if (!e->launching) return;
            const bool alive = e->pidfd >= 0;
            endLaunch(e);
            if (alive) setNotice(e, tr("%1 is running but has not opened a window").arg(e->name));
            maybeLeave(e);
        });
    }
    e->launchTimer->start(own ? OwnLaunchLimitMs : OtherLaunchLimitMs);
    if (!e->notice.isEmpty()) setNotice(e, {});
    changed(e, {LaunchingRole});
}

void DockModel::endLaunch(DockEntry *e)
{
    if (!e->launching) return;
    e->launching = false;
    if (e->launchTimer) e->launchTimer->stop();
    if (e->exitWatch) {
        e->exitWatch->setEnabled(false);
        e->exitWatch->deleteLater();
        e->exitWatch = nullptr;
    }
    if (e->pidfd >= 0) {
        ::close(e->pidfd);
        e->pidfd = -1;
    }
    changed(e, {LaunchingRole});
}

void DockModel::watchExit(DockEntry *e, qint64 pid)
{
    if (e->pidfd >= 0 || pid <= 0) return;
    const int fd = int(::syscall(SYS_pidfd_open, pid_t(pid), 0));
    if (fd < 0) return; // already gone: the window (or the grace) decides
    e->pidfd = fd;
    e->exitWatch = new QSocketNotifier(fd, QSocketNotifier::Read, this);
    connect(e->exitWatch, &QSocketNotifier::activated, this, [this, e] {
        processExited(e);
    });
}

void DockModel::processExited(DockEntry *e)
{
    if (e->exitWatch) {
        e->exitWatch->setEnabled(false);
        e->exitWatch->deleteLater();
        e->exitWatch = nullptr;
    }
    if (e->pidfd >= 0) {
        ::close(e->pidfd);
        e->pidfd = -1;
    }
    if (!e->launching) return;
    // the process may have handed over to a running instance (single-window apps, browsers): give that one a moment
    QTimer::singleShot(HandOverGraceMs, this, [this, id = e->id] {
        DockEntry *e = m_entries.value(rowOf(id));
        if (!e || !e->launching || e->pidfd >= 0) return;
        endLaunch(e);
        setNotice(e, tr("%1 quit without opening a window").arg(e->name));
        maybeLeave(e);
    });
}

void DockModel::setNotice(DockEntry *e, const QString &text)
{
    e->notice = text;
    if (!e->noticeTimer) {
        e->noticeTimer = new QTimer(this);
        e->noticeTimer->setSingleShot(true);
        connect(e->noticeTimer, &QTimer::timeout, this, [this, e] {
            e->notice.clear();
            changed(e, {NoticeRole});
            maybeLeave(e);
        });
    }
    if (text.isEmpty()) e->noticeTimer->stop(); else e->noticeTimer->start(NoticeMs);
    changed(e, {NoticeRole});
}

void DockModel::launch(int row, const QStringList &urls)
{
    DockEntry *e = m_entries.value(row);
    if (e && isLaunchpad(e) && m_launchpadToggle) {
        m_launchpadToggle();
        return;
    }
    if (!e || !e->service) return;
    auto *job = new KIO::ApplicationLauncherJob(e->service);
    if (!urls.isEmpty()) {
        QList<QUrl> list;
        for (const QString &u : urls) list << QUrl(u);
        job->setUrls(list);
    }
    const bool track = !isLaunchpad(e);
    if (track) startLaunch(e, true);
    const QString id = e->id;
    connect(job, &KJob::result, this, [this, job, id, track] {
        DockEntry *e = m_entries.value(rowOf(id));
        if (!e) return;
        if (job->error()) {
            endLaunch(e);
            setNotice(e, tr("%1 could not be opened").arg(e->name));
            qWarning() << "macdock: launching" << id << "failed:" << job->errorString();
            maybeLeave(e);
            return;
        }
        if (!track) return;
        e->pids = job->pids();
        if (!e->pids.isEmpty()) watchExit(e, e->pids.first());
    });
    job->start();
}

// ---- clicks ---------------------------------------------------------------------------------------------------

void DockModel::raiseAll(DockEntry *e)
{
    auto wins = visibleWindows(e);
    std::sort(wins.begin(), wins.end(), [this](PlasmaWindow *a, PlasmaWindow *b) {
        return m_tracker->stackIndex(a) < m_tracker->stackIndex(b);
    });
    for (PlasmaWindow *w : std::as_const(wins)) w->activate(); // bottom first: the one on top stays on top
}

void DockModel::minimizeAll(DockEntry *e)
{
    for (PlasmaWindow *w : visibleWindows(e)) w->minimize();
}

void DockModel::quit(DockEntry *e)
{
    for (PlasmaWindow *w : visibleWindows(e)) w->requestClose();
}

void DockModel::activate(int row)
{
    DockEntry *e = m_entries.value(row);
    if (!e || e->launching) return;
    const auto wins = visibleWindows(e);
    if (wins.isEmpty()) {
        launch(row);
        return;
    }
    bool active = false, allMinimized = true;
    for (PlasmaWindow *w : wins) {
        active |= w->isActive();
        allMinimized &= w->isMinimized();
    }
    if (active && !allMinimized) minimizeAll(e); else raiseAll(e);
}

void DockModel::launchApp(const QString &desktopName)
{
    DockEntry *e = m_entries.value(rowOf(desktopName));
    if (!e) {
        auto service = AppResolver::serviceFor(desktopName);
        if (!service) return;
        e = makeEntry(desktopName, service);
        insertEntry(e, m_entries.size());
    }
    const int row = rowOf(e);
    // already open: bring it forward, as the Mac's Launchpad does
    if (!visibleWindows(e).isEmpty() && !e->launching) {
        raiseAll(e);
        return;
    }
    launch(row);
}

bool DockModel::isPinned(const QString &desktopName) const
{
    const DockEntry *e = m_entries.value(rowOf(desktopName));
    return e && e->pinned;
}

void DockModel::setPinnedId(const QString &desktopName, bool keep)
{
    DockEntry *e = m_entries.value(rowOf(desktopName));
    if (!e && keep) {
        auto service = AppResolver::serviceFor(desktopName);
        if (!service) return;
        e = makeEntry(desktopName, service);
        insertEntry(e, m_entries.size());
    }
    if (e) setPinned(e, keep);
}

void DockModel::keepInDock(int row, bool keep)
{
    if (DockEntry *e = m_entries.value(row)) setPinned(e, keep);
}

// the Dock id of a dragged app: Kickoff and KRunner/Milou drag file:///…/org.kde.dolphin.desktop, older menus
// applications:org.kde.dolphin.desktop; anything that is not an app's .desktop entry is a file (opened by the icon under it)
static QString appIdForUrl(const QString &url)
{
    const QString u = url.trimmed();
    if (!u.endsWith(QLatin1String(".desktop")) && !u.startsWith(QLatin1String("applications:"))) return {};
    const KService::Ptr s = AppResolver::serviceFor(u);
    if (!s || !s->isApplication()) return {};
    QString id = s->storageId();         // org.kde.dolphin.desktop, or the full path of a .desktop file outside the menu
    if (id.isEmpty()) id = s->entryPath();
    return AppResolver::canonicalId(id);  // an installed app's file path -> its menu id (one icon with its windows)
}

bool DockModel::isApps(const QStringList &urls) const
{
    if (urls.isEmpty()) return false;
    for (const QString &u : urls)
        if (appIdForUrl(u).isEmpty()) return false;
    return true;
}

bool DockModel::addApps(const QStringList &urls, int row)
{
    bool any = false;
    for (const QString &u : urls) {
        const QString id = appIdForUrl(u);
        if (id.isEmpty()) continue;
        // where the pinned places end (they stay together, before the running ones)
        int pinnedEnd = 0;
        for (int i = 0; i < m_entries.size(); ++i)
            if (m_entries[i]->pinned) pinnedEnd = i + 1;
        DockEntry *e = m_entries.value(rowOf(id));
        if (!e) {
            // a new place, made right where it was let go (it grows open there)
            e = makeEntry(id, AppResolver::serviceFor(id));
            e->pinned = true;
            insertEntry(e, qBound(0, row, pinnedEnd));
            saveLaunchers();
        } else {
            setPinned(e, true);              // a running app's place joins the pinned ones…
            const int from = rowOf(e);
            int to = qBound(0, row, int(m_entries.size()) - 1);
            if (to > from) --to;              // `row` is a gap between places; its own place leaves one
            move(from, to);                   // …then goes where it was let go
        }
        row = rowOf(e) + 1;                  // several apps: one after the other
        any = true;
    }
    if (any) qInfo().noquote() << "macdock: kept in the Dock from a drop:" << urls.join(QLatin1Char(' '));
    return any;
}

bool DockModel::canDrop(int row) const
{
    const DockEntry *e = m_entries.value(row);
    return e && e->service && !isLaunchpad(e);
}

void DockModel::showDockMenu(int x, int y)
{
    auto *menu = new QMenu;
    menu->setAttribute(Qt::WA_DeleteOnClose);
    QMenu *pos = menu->addMenu(tr("Position on Screen"));
    auto *group = new QActionGroup(menu);
    // never Bottom (user 2026-12-18); the same key Mac Features shows, so both stay in step
    const QString now = m_dockWindow->edge();
    for (const auto &[edge, label] : {std::pair{QStringLiteral("left"), tr("Left")}, std::pair{QStringLiteral("right"), tr("Right")}}) {
        QAction *a = pos->addAction(label);
        a->setCheckable(true);
        a->setChecked(now == edge);
        group->addAction(a);
        connect(a, &QAction::triggered, this, [this, edge] {
            DockWindow::writeConfiguredEdge(edge);
            m_dockWindow->setEdge(edge);
        });
    }
    pos->setEnabled(now != QLatin1String("bottom"));
    menu->addSeparator();
    if (KService::Ptr features = KService::serviceByDesktopName(QStringLiteral("org.skeuopear.features")))
        menu->addAction(tr("Mac Features…"), this, [features] {
            auto *job = new KIO::ApplicationLauncherJob(features);
            job->start();
        });
    m_dockWindow->popupMenu(menu, QPoint(x, y));
}

void DockModel::showMenu(int row, int x, int y)
{
    DockEntry *e = m_entries.value(row);
    if (!e) return;
    const QString id = e->id;
    auto *menu = new QMenu;
    menu->setAttribute(Qt::WA_DeleteOnClose);
    const auto wins = visibleWindows(e);
    for (PlasmaWindow *w : wins) {
        QAction *a = menu->addAction(w->title.isEmpty() ? e->name : w->title);
        a->setCheckable(true);
        a->setChecked(w->isActive());
        QPointer<PlasmaWindow> pw(w);
        connect(a, &QAction::triggered, this, [pw] {
            if (pw) pw->activate();
        });
    }
    if (!wins.isEmpty()) menu->addSeparator();
    if (e->service && !isLaunchpad(e)) {
        menu->addAction(wins.isEmpty() ? tr("Open") : tr("New Window"), this, [this, id] {
            launch(rowOf(id));
        });
        for (const KServiceAction &sa : e->service->actions()) {
            if (sa.noDisplay() || sa.isSeparator()) continue;
            // our own "New Window" is already there (Konsole calls its action NewWindow, others new-window)
            const QString key = sa.name().toLower().remove(QLatin1Char('-')).remove(QLatin1Char('_'));
            if (key == QLatin1String("newwindow")) continue;
            static const int MaxActions = 5;
            if (menu->actions().size() > wins.size() + 1 + MaxActions) break;
            menu->addAction(QIcon::fromTheme(sa.icon()), sa.text(), this, [this, id, sa] {
                DockEntry *x = m_entries.value(rowOf(id));
                if (!x) return;
                auto *job = new KIO::ApplicationLauncherJob(sa);
                job->start();
            });
        }
        menu->addSeparator();
    }
    QMenu *options = menu->addMenu(tr("Options"));
    QAction *keep = options->addAction(tr("Keep in Dock"));
    keep->setCheckable(true);
    keep->setChecked(e->pinned);
    connect(keep, &QAction::toggled, this, [this, id](bool on) {
        if (DockEntry *x = m_entries.value(rowOf(id))) setPinned(x, on);
    });
    if (!wins.isEmpty()) {
        menu->addSeparator();
        menu->addAction(tr("Hide"), this, [this, id] {
            if (DockEntry *x = m_entries.value(rowOf(id))) minimizeAll(x);
        });
        menu->addAction(tr("Quit"), this, [this, id] {
            if (DockEntry *x = m_entries.value(rowOf(id))) quit(x);
        });
    }
    m_dockWindow->popupMenu(menu, QPoint(x, y));
}
