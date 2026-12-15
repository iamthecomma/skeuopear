#include "windowtracker.h"

#include <QDebug>

using WM = QtWayland::org_kde_plasma_window_management;

PlasmaWindow::PlasmaWindow(const QString &uuid_, ::org_kde_plasma_window *object)
    : QtWayland::org_kde_plasma_window(object)
    , uuid(uuid_)
{
}

PlasmaWindow::~PlasmaWindow()
{
    if (object()) {
        destroy();
    }
}

bool PlasmaWindow::isActive() const { return has(WM::state_active); }
bool PlasmaWindow::isMinimized() const { return has(WM::state_minimized); }
bool PlasmaWindow::skipsTaskbar() const { return has(WM::state_skiptaskbar); }

void PlasmaWindow::activate()
{
    set_state(WM::state_minimized | WM::state_active, WM::state_active);
}

void PlasmaWindow::minimize()
{
    set_state(WM::state_minimized, WM::state_minimized);
}

void PlasmaWindow::unminimize()
{
    set_state(WM::state_minimized, 0);
}

void PlasmaWindow::requestClose()
{
    close();
}

void PlasmaWindow::setMinimizeTarget(::wl_surface *surface, const QRect &rect)
{
    if (!surface || rect == m_minimizeTarget) {
        return;
    }
    m_minimizeTarget = rect;
    set_minimized_geometry(surface, rect.x(), rect.y(), rect.width(), rect.height());
}

void PlasmaWindow::org_kde_plasma_window_title_changed(const QString &t)
{
    title = t;
    if (ready) Q_EMIT changed();
}

void PlasmaWindow::org_kde_plasma_window_app_id_changed(const QString &a)
{
    appId = a;
    if (ready) Q_EMIT changed();
}

void PlasmaWindow::org_kde_plasma_window_state_changed(uint32_t flags)
{
    state = flags;
    if (ready) Q_EMIT changed();
}

void PlasmaWindow::org_kde_plasma_window_themed_icon_name_changed(const QString &name)
{
    themedIcon = name;
    if (ready) Q_EMIT changed();
}

void PlasmaWindow::org_kde_plasma_window_unmapped()
{
    gone = true;
    Q_EMIT unmappedSignal();
}

void PlasmaWindow::org_kde_plasma_window_initial_state()
{
    ready = true;
    Q_EMIT initialStateArrived();
}

void PlasmaWindow::org_kde_plasma_window_pid_changed(uint32_t p)
{
    pid = p;
    if (ready) Q_EMIT changed();
}

void PlasmaWindow::org_kde_plasma_window_resource_name_changed(const QString &r)
{
    resourceName = r;
    if (ready) Q_EMIT changed();
}

// ---------------------------------------------------------------------------------------------------------------

WindowManagement::WindowManagement()
    : QWaylandClientExtensionTemplate<WindowManagement>(16)
{
    initialize();
}

WindowManagement::~WindowManagement()
{
    // the interface has no destructor request before version 17; the connection's end cleans it up
}

void WindowManagement::org_kde_plasma_window_management_window_with_uuid(uint32_t, const QString &uuid)
{
    Q_EMIT windowAnnounced(uuid);
}

void WindowManagement::org_kde_plasma_window_management_stacking_order_uuid_changed(const QString &uuids)
{
    stacking = uuids.split(QLatin1Char(';'), Qt::SkipEmptyParts);
    Q_EMIT stackingChanged();
}

// ---------------------------------------------------------------------------------------------------------------

class Activation : public QObject, public QtWayland::org_kde_plasma_activation
{
    Q_OBJECT
public:
    Activation(::org_kde_plasma_activation *object, WindowTracker *tracker)
        : QtWayland::org_kde_plasma_activation(object)
        , m_tracker(tracker)
    {
    }
    ~Activation() override
    {
        if (object()) destroy();
    }
Q_SIGNALS:
    void appId(const QString &id);
    void finished();

protected:
    void org_kde_plasma_activation_app_id(const QString &id) override { Q_EMIT appId(id); }
    void org_kde_plasma_activation_finished() override { Q_EMIT finished(); }

private:
    WindowTracker *m_tracker;
};

class ActivationFeedback : public QWaylandClientExtensionTemplate<ActivationFeedback>, public QtWayland::org_kde_plasma_activation_feedback
{
    Q_OBJECT
public:
    explicit ActivationFeedback(WindowTracker *tracker)
        : QWaylandClientExtensionTemplate<ActivationFeedback>(1)
        , m_tracker(tracker)
    {
        initialize();
    }
    ~ActivationFeedback() override
    {
        if (isInitialized()) destroy();
    }

protected:
    void org_kde_plasma_activation_feedback_activation(::org_kde_plasma_activation *id) override
    {
        auto *a = new Activation(id, m_tracker);
        const quintptr token = quintptr(a);
        connect(a, &Activation::appId, m_tracker, [this, token](const QString &app) {
            Q_EMIT m_tracker->launchStarted(app, token);
        });
        connect(a, &Activation::finished, m_tracker, [this, a, token] {
            Q_EMIT m_tracker->launchFinished(token);
            a->deleteLater();
        });
    }

private:
    WindowTracker *m_tracker;
};

// ---------------------------------------------------------------------------------------------------------------

WindowTracker::WindowTracker(QObject *parent)
    : QObject(parent)
{
    m_wm = new WindowManagement;
    connect(m_wm, &WindowManagement::windowAnnounced, this, &WindowTracker::add);
    connect(m_wm, &WindowManagement::stackingChanged, this, &WindowTracker::stackingChanged);
    connect(m_wm, &WindowManagement::activeChanged, this, [this] {
        qInfo() << "macdock: window management" << (m_wm->isActive() ? "bound" : "lost");
    });
    m_feedback = new ActivationFeedback(this);
}

WindowTracker::~WindowTracker()
{
    qDeleteAll(m_windows);
    delete m_feedback;
    delete m_wm;
}

bool WindowTracker::isActive() const
{
    return m_wm && m_wm->isActive();
}

void WindowTracker::add(const QString &uuid)
{
    if (m_windows.contains(uuid)) {
        return;
    }
    auto *w = new PlasmaWindow(uuid, m_wm->get_window_by_uuid(uuid));
    m_windows.insert(uuid, w);
    connect(w, &PlasmaWindow::initialStateArrived, this, [this, w] {
        Q_EMIT windowAdded(w);
    });
    connect(w, &PlasmaWindow::changed, this, [this, w] {
        Q_EMIT windowChanged(w);
    });
    connect(w, &PlasmaWindow::unmappedSignal, this, [this, w] {
        m_windows.remove(w->uuid);
        if (w->ready) {
            Q_EMIT windowRemoved(w);
        }
        w->deleteLater();
    });
}

#include "windowtracker.moc"
