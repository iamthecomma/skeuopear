// macdock — every window on the desktop through KWin's org_kde_plasma_window_management (a versioned Wayland
// protocol KWin gives to programs that declare it in their .desktop file), and app launches announced by
// org_kde_plasma_activation_feedback (Launchpad, KRunner...), so their icon can breathe too.
#pragma once

#include <QHash>
#include <QObject>
#include <QPointer>
#include <QRect>
#include <QtWaylandClient/QWaylandClientExtension>

#include "qwayland-plasma-window-management.h"

class PlasmaWindow : public QObject, public QtWayland::org_kde_plasma_window
{
    Q_OBJECT
public:
    PlasmaWindow(const QString &uuid, ::org_kde_plasma_window *object);
    ~PlasmaWindow() override;

    QString uuid;
    QString title;
    QString appId;
    QString resourceName;
    QString themedIcon;
    quint32 pid = 0;
    quint32 state = 0;
    bool ready = false; // initial_state arrived: every property above is known
    bool gone = false;  // unmapped

    bool has(quint32 flag) const { return state & flag; }
    bool isActive() const;
    bool isMinimized() const;
    bool skipsTaskbar() const;

    void activate();
    void minimize();
    void unminimize();
    void requestClose();
    void setMinimizeTarget(::wl_surface *surface, const QRect &rect);

Q_SIGNALS:
    void initialStateArrived();
    void changed();
    void unmappedSignal();

protected:
    void org_kde_plasma_window_title_changed(const QString &title) override;
    void org_kde_plasma_window_app_id_changed(const QString &app_id) override;
    void org_kde_plasma_window_state_changed(uint32_t flags) override;
    void org_kde_plasma_window_themed_icon_name_changed(const QString &name) override;
    void org_kde_plasma_window_unmapped() override;
    void org_kde_plasma_window_initial_state() override;
    void org_kde_plasma_window_pid_changed(uint32_t pid) override;
    void org_kde_plasma_window_resource_name_changed(const QString &resource_name) override;

private:
    QRect m_minimizeTarget;
};

class WindowManagement : public QWaylandClientExtensionTemplate<WindowManagement>, public QtWayland::org_kde_plasma_window_management
{
    Q_OBJECT
public:
    WindowManagement();
    ~WindowManagement() override;

    // uuids bottom to top
    QStringList stacking;

Q_SIGNALS:
    void windowAnnounced(const QString &uuid);
    void stackingChanged();

protected:
    void org_kde_plasma_window_management_window_with_uuid(uint32_t id, const QString &uuid) override;
    void org_kde_plasma_window_management_stacking_order_uuid_changed(const QString &uuids) override;
};

class ActivationFeedback;

class WindowTracker : public QObject
{
    Q_OBJECT
public:
    explicit WindowTracker(QObject *parent = nullptr);
    ~WindowTracker() override;

    bool isActive() const;
    QList<PlasmaWindow *> windows() const { return m_windows.values(); }
    int stackIndex(const PlasmaWindow *w) const { return m_wm ? m_wm->stacking.indexOf(w->uuid) : -1; }

Q_SIGNALS:
    void windowAdded(PlasmaWindow *w);     // after its initial state
    void windowChanged(PlasmaWindow *w);
    void windowRemoved(PlasmaWindow *w);   // deleted right after this
    void stackingChanged();
    void launchStarted(const QString &appId, quintptr token);   // someone else launched an app (KWin's feedback)
    void launchFinished(quintptr token);

private:
    void add(const QString &uuid);
    WindowManagement *m_wm = nullptr;
    ActivationFeedback *m_feedback = nullptr;
    QHash<QString, PlasmaWindow *> m_windows;
};
