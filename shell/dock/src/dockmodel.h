// macdock — the Dock's app places: pinned launchers (in the user's order) and running apps, their windows,
// and the launch state behind the breathing light.
#pragma once

#include <QAbstractListModel>
#include <functional>
#include <QElapsedTimer>
#include <QPointer>
#include <QRect>
#include <QSet>
#include <QTimer>
#include <KService>

#include "appresolver.h"
#include "windowtracker.h"

class QSocketNotifier;
class DockWindow;

struct DockEntry {
    QString id;               // desktop id, "window:<app id>" for a window no installed app claims
    QString name;
    QString icon;
    KService::Ptr service;
    bool pinned = false;
    bool leaving = false;     // QML plays the way out, then calls finishLeave()
    QList<QPointer<PlasmaWindow>> windows;
    QRect iconRect;           // in the Dock window: the minimise target (Genie flies here)

    // launch → breathing light, until a new window of the app appears
    bool launching = false;
    bool ownLaunch = false;   // started by us (we know its process)
    QList<qint64> pids;
    int pidfd = -1;
    QSocketNotifier *exitWatch = nullptr;
    QTimer *launchTimer = nullptr;
    QSet<quintptr> feedback;  // KWin's launch announcements for it
    QString notice;           // a short line shown beside the icon (a launch that failed or never showed a window)
    QTimer *noticeTimer = nullptr;
};

class DockModel : public QAbstractListModel
{
    Q_OBJECT
    Q_PROPERTY(int count READ count NOTIFY countChanged)
public:
    enum Roles {
        IdRole = Qt::UserRole + 1,
        NameRole,
        IconRole,
        PinnedRole,
        RunningRole,
        ActiveRole,
        LaunchingRole,
        LeavingRole,
        NoticeRole,
        WindowCountRole,
        IsLaunchpadRole,
    };
    Q_ENUM(Roles)

    DockModel(WindowTracker *tracker, DockWindow *dockWindow, QObject *parent = nullptr);
    ~DockModel() override;

    int rowCount(const QModelIndex &parent = {}) const override;
    QVariant data(const QModelIndex &index, int role) const override;
    QHash<int, QByteArray> roleNames() const override;
    int count() const { return m_entries.size(); }

    Q_INVOKABLE void activate(int row);                 // click
    Q_INVOKABLE void launch(int row, const QStringList &urls = {}); // also files dropped on the icon
    Q_INVOKABLE void showMenu(int row, int x, int y);    // right click (window coordinates)
    // the Dock's own menu (right click on the divider, as on the Mac): Position on Screen > Left / Right (FEAT1, R2-10)
    Q_INVOKABLE void showDockMenu(int x, int y);
    Q_INVOKABLE void move(int from, int to);             // drag to reorder (pinned places)
    Q_INVOKABLE void finishLeave(const QString &id);
    Q_INVOKABLE void setIconRect(int row, int x, int y, int w, int h);
    Q_INVOKABLE bool canDrop(int row) const;
    Q_INVOKABLE void keepInDock(int row, bool keep);    // the menu's Keep in Dock; dragging an icon off the Dock
    // apps dragged in from elsewhere (Kickoff, KRunner, Spotlight, Dolphin: their .desktop file's URL):
    // isApps = every URL is an installed app; addApps keeps them in the Dock at `row` (C6, user 2026-12-18)
    Q_INVOKABLE bool isApps(const QStringList &urls) const;
    Q_INVOKABLE bool addApps(const QStringList &urls, int row);

    // Launchpad: launch an app by desktop name through the Dock (light + notices, a place appears while it runs),
    // and its menu's Keep in Dock
    void launchApp(const QString &desktopName);
    bool isPinned(const QString &desktopName) const;
    void setPinnedId(const QString &desktopName, bool keep);
    QStringList pinnedIds() const;                       // the kept apps, Dock order (KEEP1: launchers' menus)
    // the Launchpad place opens Launchpad inside the Dock (LaunchpadHost) instead of running launchpad-open
    void setLaunchpadToggle(std::function<void()> toggle) { m_launchpadToggle = std::move(toggle); }

    // the launchers of the Plasma Dock panel (left edge) as desktop ids, Launchpad first when it is there
    static QStringList importFromPlasma();

Q_SIGNALS:
    void countChanged();
    void pinnedChanged(const QStringList &ids);          // after every save of the kept apps (KEEP1)

private:
    int rowOf(const QString &id) const;
    int rowOf(const DockEntry *e) const;
    DockEntry *entryFor(PlasmaWindow *w, bool create);
    DockEntry *makeEntry(const QString &id, const KService::Ptr &service);
    void insertEntry(DockEntry *e, int row);
    void changed(DockEntry *e, const QList<int> &roles = {});
    void windowAdded(PlasmaWindow *w);
    void windowChanged(PlasmaWindow *w);
    void windowRemoved(PlasmaWindow *w);
    void dropWindow(PlasmaWindow *w);
    void startLaunch(DockEntry *e, bool own);
    void endLaunch(DockEntry *e);
    void watchExit(DockEntry *e, qint64 pid);
    void processExited(DockEntry *e);
    void setNotice(DockEntry *e, const QString &text);
    void maybeLeave(DockEntry *e);
    void setPinned(DockEntry *e, bool pinned);
    void quit(DockEntry *e);
    void minimizeAll(DockEntry *e);
    void raiseAll(DockEntry *e);
    QList<PlasmaWindow *> visibleWindows(const DockEntry *e) const;
    void loadLaunchers();
    void saveLaunchers();
    bool isLaunchpad(const DockEntry *e) const;

    WindowTracker *m_tracker;
    DockWindow *m_dockWindow;
    AppResolver m_resolver;
    QList<DockEntry *> m_entries;
    QHash<PlasmaWindow *, DockEntry *> m_windowEntry;
    QHash<quintptr, QString> m_feedbackEntry;  // KWin launch token → entry id
    std::function<void()> m_launchpadToggle;
};
