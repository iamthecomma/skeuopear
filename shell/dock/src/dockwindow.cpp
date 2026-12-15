#include "dockwindow.h"

#include <KConfig>
#include <KConfigGroup>
#include <LayerShellQt/Window>
#include <QGuiApplication>
#include <QMenu>
#include <QScreen>
#include <qpa/qplatformnativeinterface.h>

DockWindow::DockWindow(int thickness, int width)
    : m_thickness(thickness)
    , m_menuBar(readMenuBarHeight())
{
    s_instance = this;
    connect(this, &QWindow::heightChanged, this, &DockWindow::topInsetChanged);
    setColor(Qt::transparent);
    setResizeMode(QQuickView::SizeRootObjectToView);
    setTitle(QStringLiteral("Dock"));
    if (QScreen *s = QGuiApplication::primaryScreen()) {
        setScreen(s);
        resize(width, s->geometry().height());
    } else {
        resize(width, 800);
    }

    auto *layer = LayerShellQt::Window::get(this);
    layer->setScope(QStringLiteral("dock"));
    layer->setLayer(LayerShellQt::Window::LayerTop);
    layer->setAnchors(LayerShellQt::Window::Anchors(LayerShellQt::Window::AnchorLeft | LayerShellQt::Window::AnchorTop
                                                    | LayerShellQt::Window::AnchorBottom));
    layer->setExclusiveZone(thickness);
    layer->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityNone);
    layer->setActivateOnShow(false);
    layer->setDesiredSize(QSize(width, 0));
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
