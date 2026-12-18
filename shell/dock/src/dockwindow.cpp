#include "dockwindow.h"

#include <KConfig>
#include <KConfigGroup>
#include <KSharedConfig>
#include <QDBusConnection>
#include <QDBusConnectionInterface>
#include <QDBusMessage>
#include <QDBusServiceWatcher>
#include <QDebug>
#include <LayerShellQt/Window>
#include <QGuiApplication>
#include <QMenu>
#include <QScreen>
#include <qpa/qplatformnativeinterface.h>

DockWindow::DockWindow(int thickness, int width, const QString &edge)
    : m_thickness(thickness)
    , m_maxAcross(width)
    , m_across(width)
    , m_edge(edge == QLatin1String("right") || edge == QLatin1String("bottom") ? edge : QStringLiteral("left"))
    , m_menuBar(m_edge == QLatin1String("bottom") ? 0 : readMenuBarHeight())
{
    s_instance = this;
    connect(this, &QWindow::heightChanged, this, &DockWindow::topInsetChanged);
    setColor(Qt::transparent);
    setResizeMode(QQuickView::SizeRootObjectToView);
    setTitle(QStringLiteral("Dock"));
    const bool bottom = m_edge == QLatin1String("bottom");
    if (QScreen *s = QGuiApplication::primaryScreen()) {
        setScreen(s);
        resize(bottom ? QSize(s->geometry().width(), width) : QSize(width, s->geometry().height()));
    } else {
        resize(bottom ? QSize(1280, width) : QSize(width, 800));
    }

    auto *layer = LayerShellQt::Window::get(this);
    layer->setScope(QStringLiteral("dock"));
    layer->setLayer(LayerShellQt::Window::LayerTop);
    applyAnchors();
    layer->setExclusiveZone(thickness);
    layer->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityNone);
    layer->setActivateOnShow(false);
    layer->setDesiredSize(bottom ? QSize(0, width) : QSize(width, 0));

    // the desktop's icons keep out of the Dock's strip too (GOAL #79, user 2026-12-18 12:14): see reserveDesktop()
    auto *plasma = new QDBusServiceWatcher(QStringLiteral("org.kde.plasmashell"), QDBusConnection::sessionBus(),
                                           QDBusServiceWatcher::WatchForRegistration, this);
    connect(plasma, &QDBusServiceWatcher::serviceRegistered, this, &DockWindow::reserveDesktop);
    connect(this, &QWindow::screenChanged, this, [this](QScreen *s) {
        if (s) connect(s, &QScreen::geometryChanged, this, &DockWindow::reserveDesktop, Qt::UniqueConnection);
        reserveDesktop();
    });
    if (QScreen *s = screen()) connect(s, &QScreen::geometryChanged, this, &DockWindow::reserveDesktop);
    reserveDesktop();
}

// The strip the Dock reserves is ONE line for everything that must stay clear of it: the layer-shell exclusive zone
// (KWin: maximised and tiled windows stop beside the Dock) and, here, the Plasma desktop's icon area. plasmashell
// computes the desktop's available rect from its own panels only and never reads other clients' exclusive zones;
// its StrutManager (org.kde.PlasmaShell /StrutManager) intersects that rect with what a running D-Bus service tells
// it, and forgets it when the service goes away (the Dock quits). Sent again whenever the line can move: the edge
// (left/right, live), the screen's geometry, or plasmashell (re)starting. The width is the exclusive zone
// (thickness), the slab's visible width — never the room for labels beside it.
void DockWindow::reserveDesktop()
{
    QScreen *s = screen();
    if (!s) return;
    QDBusConnection bus = QDBusConnection::sessionBus();
    const QString service = QStringLiteral("org.skeuopear.macdock");
    // StrutManager accepts only a registered service name (it watches it to drop the rect when the Dock quits)
    if (!bus.interface()->isServiceRegistered(service)) bus.registerService(service);
    QRect r = s->geometry();
    if (m_edge == QLatin1String("bottom")) r.setBottom(r.bottom() - m_thickness);
    else if (m_edge == QLatin1String("right")) r.setRight(r.right() - m_thickness);
    else r.setLeft(r.left() + m_thickness);
    QDBusMessage m = QDBusMessage::createMethodCall(QStringLiteral("org.kde.plasmashell"), QStringLiteral("/StrutManager"),
                                                    QStringLiteral("org.kde.PlasmaShell.StrutManager"),
                                                    QStringLiteral("setAvailableScreenRect"));
    m << service << s->name() << r;
    bus.asyncCall(m); // never wait on plasmashell (it may be starting, busy or absent: nested tests)
    qInfo().noquote() << "macdock: desktop icons kept out of the Dock strip:" << s->name() << r;
}

void DockWindow::applyAnchors()
{
    using LW = LayerShellQt::Window;
    auto *layer = LW::get(this);
    if (m_edge == QLatin1String("bottom"))
        layer->setAnchors(LW::Anchors(LW::AnchorBottom | LW::AnchorLeft | LW::AnchorRight));
    else
        layer->setAnchors(LW::Anchors((m_edge == QLatin1String("right") ? LW::AnchorRight : LW::AnchorLeft) | LW::AnchorTop
                                      | LW::AnchorBottom));
}

void DockWindow::setEdge(const QString &edge)
{
    const QString e = edge == QLatin1String("right") ? edge : QStringLiteral("left");
    if (e == m_edge || m_edge == QLatin1String("bottom")) return;
    m_edge = e;
    applyAnchors(); // layer-shell-qt sends set_anchor + commit on a shown surface; same size on both sides
    qInfo().noquote() << "macdock: Dock moved to the" << m_edge << "edge";
    reserveDesktop();
    Q_EMIT edgeChanged();
}

QString DockWindow::configuredEdge()
{
    KSharedConfig::Ptr rc = KSharedConfig::openConfig(QStringLiteral("skeuopearrc"));
    QString e;
    // not migrated yet (settings-migrate marks [Migration] Settings=1 at the next login): the old key, read once more
    // (it comes first: /etc/xdg's Position=left would hide it otherwise)
    if (rc->group(QStringLiteral("Migration")).readEntry("Settings", 0) != 1)
        e = KConfig(QStringLiteral("macdockrc")).group(QStringLiteral("General")).readEntry("edge", QString());
    if (e.isEmpty()) e = rc->group(QStringLiteral("Dock")).readEntry("Position", QString());
    return e == QLatin1String("right") ? e : QStringLiteral("left");
}

void DockWindow::writeConfiguredEdge(const QString &edge)
{
    KSharedConfig::Ptr rc = KSharedConfig::openConfig(QStringLiteral("skeuopearrc"));
    KConfigGroup g = rc->group(QStringLiteral("Dock"));
    g.writeEntry("Position", edge == QLatin1String("right") ? edge : QStringLiteral("left"), KConfig::Notify);
    rc->sync();
    // the old key must not win over the new choice before the one-time migration ran (dockwindow configuredEdge)
    KConfig old(QStringLiteral("macdockrc"), KConfig::SimpleConfig);
    KConfigGroup og = old.group(QStringLiteral("General"));
    if (og.hasKey("edge")) {
        og.deleteEntry("edge");
        old.sync();
    }
}

int DockWindow::readMenuBarHeight()
{
    // the menu bar is the Plasma panel on the top edge; its thickness is in plasmashellrc
    KConfig applets(QStringLiteral("plasma-org.kde.plasma.desktop-appletsrc"), KConfig::SimpleConfig);
    KConfigGroup containments(&applets, QStringLiteral("Containments"));
    KConfig shell(QStringLiteral("plasmashellrc"), KConfig::SimpleConfig);
    for (const QString &c : containments.groupList()) {
        KConfigGroup cg(&containments, c);
        if (cg.readEntry("plugin") != QLatin1String("org.kde.panel") || cg.readEntry("location", 0) != 3) continue;
        const int t = KConfigGroup(&shell, QStringLiteral("PlasmaViews")).group(QStringLiteral("Panel ") + c)
                          .group(QStringLiteral("Defaults")).readEntry("thickness", 0);
        if (t > 0) return t;
    }
    return 0;
}

void DockWindow::setAcross(int across)
{
    across = qBound(m_thickness, across, m_maxAcross);
    if (across == m_across) return;
    m_across = across;
    const bool bottom = m_edge == QLatin1String("bottom");
    // layer-shell: the new size goes to KWin (set_size), which answers with a configure; Qt draws the next frame at it
    LayerShellQt::Window::get(this)->setDesiredSize(bottom ? QSize(0, across) : QSize(across, 0));
    if (bottom) resize(width(), across);
    else resize(across, height());
}

void DockWindow::setInputRects(const QVariantList &rects)
{
    QRegion r;
    for (const QVariant &v : rects) {
        const QRectF f = v.toRectF();
        r += f.toAlignedRect();
    }
    if (r == m_input) return;
    m_input = r;
    setMask(r);
}

::wl_surface *DockWindow::surface()
{
    auto *native = QGuiApplication::platformNativeInterface();
    if (!native) return nullptr;
    return static_cast<::wl_surface *>(native->nativeResourceForWindow("surface", this));
}

void DockWindow::popupMenu(QMenu *menu, const QPoint &pos)
{
    // STYLE1 (his Live comment c2612181133479b0a): polish BEFORE the native window exists. winId() on an unpolished
    // menu made an opaque surface (the style sets WA_TranslucentBackground in polish, too late for the window format),
    // so the rounded menu sat on a black, square-cornered rectangle.
    menu->ensurePolished();
    menu->winId();
    if (menu->windowHandle()) menu->windowHandle()->setTransientParent(this);
    menu->popup(mapToGlobal(pos));
}

void DockWindow::setFocusable(bool on)
{
    auto *layer = LayerShellQt::Window::get(this);
    layer->setKeyboardInteractivity(on ? LayerShellQt::Window::KeyboardInteractivityOnDemand
                                       : LayerShellQt::Window::KeyboardInteractivityNone);
    if (on) requestActivate();
}

int DockWindow::topInset() const
{
    const int screenH = screen() ? screen()->geometry().height() : height();
    const int above = screenH - height(); // what the compositor already left out above (and below) the window
    return qMax(0, m_menuBar - above);
}
