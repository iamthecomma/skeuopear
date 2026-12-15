#include "launchpadhost.h"
#include "dockwindow.h"

#include "dockmodel.h"

#include <KApplicationTrader>
#include <KConfig>
#include <KConfigGroup>
#include <KGlobalAccel>
#include <KIO/ApplicationLauncherJob>
#include <KService>
#include <KServiceAction>
#include <KServiceGroup>
#include <KSycoca>
#include <LayerShellQt/Window>
#include <QAction>
#include <QDBusConnection>
#include <QDBusInterface>
#include <QDBusReply>
#include <QDir>
#include <QFileInfo>
#include <QFile>
#include <QGuiApplication>
#include <QJsonDocument>
#include <QMenu>
#include <QQmlComponent>
#include <QQmlContext>
#include <QQmlEngine>
#include <QQuickWindow>
#include <QScreen>
#include <QSet>
#include <QStandardPaths>
#include <QUrl>

namespace {
const QString Prefix = QStringLiteral("applications:");
const QString LaunchpadDesktop = QStringLiteral("org.fedoramountainlion.launchpad.desktop");

// "applications:org.kde.dolphin.desktop" (the widget's ids, kept so its arrangement carries over) → "org.kde.dolphin"
QString desktopName(const QString &id)
{
    QString s = id.startsWith(Prefix) ? id.mid(Prefix.size()) : id;
    if (s.endsWith(QLatin1String(".desktop"))) s.chop(8);
    return s;
}

void walk(const KServiceGroup::Ptr &group, const QString &category, QVariantList &out, QSet<QString> &seen)
{
    // sorted, without NoDisplay entries, as Plasma's own menu (Kicker's AppsModel) lists them
    const KServiceGroup::List list = group->entries(true, true, false, false);
    for (const KSycocaEntry::Ptr &p : list) {
        if (p->isType(KST_KServiceGroup)) {
            KServiceGroup::Ptr sub(static_cast<KServiceGroup *>(p.data()));
            if (sub->noDisplay()) continue;
            walk(sub, category.isEmpty() ? sub->caption() : category, out, seen);
        } else if (p->isType(KST_KService)) {
            KService::Ptr s(static_cast<KService *>(p.data()));
            if (!s->isApplication() || s->noDisplay() || !s->showInCurrentDesktop() || s->exec().isEmpty()) continue;
            const QString id = Prefix + s->storageId();
            if (s->storageId() == LaunchpadDesktop || seen.contains(id)) continue;
            seen.insert(id);
            out.append(QVariantMap{{QStringLiteral("id"), id},
                                   {QStringLiteral("name"), s->name()},
                                   {QStringLiteral("icon"), s->icon()},
                                   {QStringLiteral("category"), category}});
        }
    }
}
}

static void installDockAboveScript();   // below, next to raising the Dock

LaunchpadHost::LaunchpadHost(QQmlEngine *engine, DockModel *dock, const QString &skin, QObject *parent)
    : QObject(parent)
    , m_engine(engine)
    , m_dock(dock)
    , m_skin(skin)
{
    KConfig rc(QStringLiteral("macdockrc"));
    KConfigGroup g = rc.group(QStringLiteral("Launchpad"));
    if (!g.hasKey("layout")) {
        importFromWidget();
        rc.reparseConfiguration();
    }
    m_layout = g.readEntry("layout", QString());
    m_hidden = g.readEntry("hiddenApps", QStringList());
    collect();
    connect(KSycoca::self(), &KSycoca::databaseChanged, this, &LaunchpadHost::collect);

    // `launchpad-open` (the Application Launcher's Launchpad entry, KRunner) and tests: one D-Bus call
    QDBusConnection bus = QDBusConnection::sessionBus();
    bus.registerService(QStringLiteral("org.fedoramountainlion.macdock"));
    bus.registerObject(QStringLiteral("/Launchpad"), this, QDBusConnection::ExportScriptableSlots);

    // Meta+F4 (the widget's key, now the Dock's): the same KGlobalAccel component every time, so a key the user
    // set in System Settings › Shortcuts stays theirs
    auto *action = new QAction(tr("Launchpad"), this);
    action->setObjectName(QStringLiteral("launchpad"));
    action->setProperty("componentName", QStringLiteral("macdock"));
    action->setProperty("componentDisplayName", QStringLiteral("Dock"));
    const QList<QKeySequence> metaF4{QKeySequence(Qt::META | Qt::Key_F4)};
    KGlobalAccel::self()->setDefaultShortcut(action, metaF4);
    KGlobalAccel::self()->setShortcut(action, metaF4);
    // nothing stored (a first start while the Launchpad widget still held the key leaves an empty entry): claim it now
    if (KGlobalAccel::self()->shortcut(action).isEmpty())
        KGlobalAccel::self()->setShortcut(action, metaF4, KGlobalAccel::NoAutoloading);
    connect(action, &QAction::triggered, this, &LaunchpadHost::toggle);
}

LaunchpadHost::~LaunchpadHost()
{
    delete m_window;
}

void LaunchpadHost::importFromWidget()
{
    if (KConfig(QStringLiteral("macdockrc")).group(QStringLiteral("Launchpad")).hasKey("layout")) return;
    // once: the Launchpad widget's arrangement and removed apps (plasma-org.kde.plasma.desktop-appletsrc)
    KConfig applets(QStringLiteral("plasma-org.kde.plasma.desktop-appletsrc"), KConfig::SimpleConfig);
    KConfigGroup containments(&applets, QStringLiteral("Containments"));
    QString layout;
    QStringList hidden;
    bool found = false;
    for (const QString &c : containments.groupList()) {
        KConfigGroup appletsGroup = containments.group(c).group(QStringLiteral("Applets"));
        for (const QString &a : appletsGroup.groupList()) {
            KConfigGroup ag = appletsGroup.group(a);
            if (ag.readEntry("plugin") != QLatin1String("org.fedoramountainlion.launchpad")) continue;
            KConfigGroup general = ag.group(QStringLiteral("Configuration")).group(QStringLiteral("General"));
            layout = general.readEntry("layout", QString());
            hidden = general.readEntry("hiddenApps", QStringList());
            found = true;
            break;
        }
        if (found) break;
    }
    KConfig rc(QStringLiteral("macdockrc"));
    KConfigGroup g = rc.group(QStringLiteral("Launchpad"));
    g.writeEntry("layout", layout);
    g.writeEntry("hiddenApps", hidden);
    g.writeEntry("importedFrom", found ? QStringLiteral("plasma-org.kde.plasma.desktop-appletsrc") : QStringLiteral("nothing (new)"));
    g.sync();
}

void LaunchpadHost::collect()
{
    QVariantList list;
    QSet<QString> seen;
    if (KServiceGroup::Ptr root = KServiceGroup::root(); root && root->isValid()) walk(root, QString(), list, seen);
    if (list == m_apps) return;
    m_apps = list;
    Q_EMIT appsChanged();
}

bool LaunchpadHost::load()
{
    QQmlComponent component(m_engine, QUrl(QStringLiteral("qrc:/qml/launchpad/LaunchpadWindow.qml")));
    auto *context = new QQmlContext(m_engine->rootContext(), this);
    context->setContextProperty(QStringLiteral("host"), this);
    QObject *obj = component.beginCreate(context);
    m_window = qobject_cast<QQuickWindow *>(obj);
    if (!m_window) {
        qWarning().noquote() << "macdock: Launchpad did not load:" << component.errorString();
        delete obj;
        return false;
    }
    // a QML Window may already have its platform window: layer-shell must be set before it exists
    const bool early = m_window->handle() != nullptr;
    if (early) m_window->destroy();
    // full screen above everything (the menu bar and the Dock too, as the widget's window was), all keys while open
    if (QScreen *s = QGuiApplication::primaryScreen()) m_window->setScreen(s);
    auto *layer = LayerShellQt::Window::get(m_window);
    layer->setScope(QStringLiteral("launchpad"));
    layer->setLayer(LayerShellQt::Window::LayerOverlay);
    layer->setAnchors(LayerShellQt::Window::Anchors(LayerShellQt::Window::AnchorLeft | LayerShellQt::Window::AnchorRight
                                                    | LayerShellQt::Window::AnchorTop | LayerShellQt::Window::AnchorBottom));
    layer->setExclusiveZone(-1);
    layer->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityExclusive);
    layer->setActivateOnShow(true);
    component.completeCreate();
    installDockAboveScript();
    qInfo() << "macdock: Launchpad window ready" << (early ? "(platform window made early, remade)" : "");
    return true;
}

void LaunchpadHost::toggle()
{
    Q_EMIT toggleRequested();
}

void LaunchpadHost::setShown(bool shown)
{
    if (!m_window) return;
    if (shown) {
        if (QScreen *s = m_window->screen()) m_window->resize(s->geometry().size());
        m_window->show();
        m_window->requestActivate();
        // the Dock stays visible above Launchpad: both are in the overlay layer then, and the KWin script
        // (installDockAboveScript) puts the Dock on top of it within that layer
        if (DockWindow *d = DockWindow::instance()) d->setRaised(true);
    } else {
        m_window->hide();
        if (DockWindow *d = DockWindow::instance()) d->setRaised(false);
    }
}

// Dock above Launchpad. Both are layer-shell surfaces in the overlay layer while Launchpad is open, and KWin keeps
// its own order inside a layer: a layer change keeps the old place, and mapping the Dock again did not move it
// either (R1I3, nested KWin 6.8: stacking dumps). A KWin script raises the Dock whenever Launchpad (our full-screen
// surface) appears or is activated, inside the compositor, so there is no frame with the Dock under it.
// Loaded once per Dock start over KWin's D-Bus scripting interface (as kdotool does); without KWin nothing happens.
static void installDockAboveScript()
{
    static const QString name = QStringLiteral("macdock-dock-above-launchpad");
    const QString path = QStandardPaths::writableLocation(QStandardPaths::RuntimeLocation) + QStringLiteral("/macdock-dock-above.js");
    QFile f(path);
    if (!f.open(QIODevice::WriteOnly | QIODevice::Truncate)) return;
    f.write(R"JS(
const ours = w => w && w.resourceClass === "macdock";
const isLaunchpad = w => ours(w) && w.output && w.frameGeometry.width >= w.output.geometry.width
                         && w.frameGeometry.height >= w.output.geometry.height;
function lift(w) {
    if (!isLaunchpad(w)) return;
    for (const d of workspace.stackingOrder)
        if (ours(d) && !isLaunchpad(d)) workspace.raiseWindow(d);
}
workspace.windowAdded.connect(lift);
workspace.windowActivated.connect(lift);
)JS");
    f.close();
    QDBusInterface scripting(QStringLiteral("org.kde.KWin"), QStringLiteral("/Scripting"), QStringLiteral("org.kde.kwin.Scripting"));
    if (!scripting.isValid()) return;
    scripting.call(QStringLiteral("unloadScript"), name);   // a script from an earlier Dock run
    const QDBusReply<int> id = scripting.call(QStringLiteral("loadScript"), path, name);
    if (!id.isValid() || id.value() < 0) {
        qWarning().noquote() << "macdock: KWin did not load the Dock-above-Launchpad script:" << id.error().message();
        return;
    }
    QDBusInterface(QStringLiteral("org.kde.KWin"), QStringLiteral("/Scripting/Script") + QString::number(id.value()),
                   QStringLiteral("org.kde.kwin.Script")).call(QStringLiteral("run"));
    qInfo() << "macdock: KWin script" << name << "loaded";
}

void LaunchpadHost::setLayout(const QString &json)
{
    if (json == m_layout) return;
    m_layout = json;
    KConfig rc(QStringLiteral("macdockrc"));
    rc.group(QStringLiteral("Launchpad")).writeEntry("layout", json);
    rc.sync();
    Q_EMIT layoutChanged();
}

void LaunchpadHost::setHiddenApps(const QStringList &ids)
{
    if (ids == m_hidden) return;
    m_hidden = ids;
    KConfig rc(QStringLiteral("macdockrc"));
    rc.group(QStringLiteral("Launchpad")).writeEntry("hiddenApps", ids);
    rc.sync();
    Q_EMIT hiddenAppsChanged();
}

QVariant LaunchpadHost::testData() const
{
    QFile f(qEnvironmentVariable("MACDOCK_LAUNCHPAD_TEST"));
    if (f.fileName().isEmpty() || !f.open(QIODevice::ReadOnly)) return {};
    return QJsonDocument::fromJson(f.readAll()).toVariant();
}

void LaunchpadHost::launch(const QString &id)
{
    // through the Dock, so its light breathes from this click until the window appears (as from the Dock's own icon)
    m_dock->launchApp(desktopName(id));
}

QVariantList LaunchpadHost::actionsFor(const QString &id) const
{
    QVariantList out;
    KService::Ptr s = KService::serviceByDesktopName(desktopName(id));
    if (!s) return out;
    for (const KServiceAction &a : s->actions()) {
        if (a.noDisplay() || a.text().isEmpty()) continue;
        out.append(QVariantMap{{QStringLiteral("text"), a.text()}, {QStringLiteral("icon"), a.icon()},
                               {QStringLiteral("actionId"), QStringLiteral("action:") + a.name()}});
    }
    if (!out.isEmpty()) out.append(QVariantMap{{QStringLiteral("type"), QStringLiteral("separator")}});
    out.append(QVariantMap{{QStringLiteral("text"), tr("Keep in Dock")}, {QStringLiteral("checkable"), true},
                           {QStringLiteral("checked"), m_dock->isPinned(desktopName(id))},
                           {QStringLiteral("actionId"), QStringLiteral("keepInDock")}});
    return out;
}

void LaunchpadHost::runAction(const QString &id, const QString &actionId)
{
    const QString name = desktopName(id);
    if (actionId == QLatin1String("keepInDock")) {
        m_dock->setPinnedId(name, !m_dock->isPinned(name));
        return;
    }
    KService::Ptr s = KService::serviceByDesktopName(name);
    if (!s || !actionId.startsWith(QLatin1String("action:"))) return;
    const QString want = actionId.mid(7);
    for (const KServiceAction &a : s->actions()) {
        if (a.name() != want) continue;
        auto *job = new KIO::ApplicationLauncherJob(a);
        job->start();
        return;
    }
}

// a wallpaper package (a folder with contents/images[_dark]/WxH.ext): the picture for this screen
static QString packagePicture(const QString &dir, const QSize &screen)
{
    const QString scheme = KConfig(QStringLiteral("kdeglobals")).group(QStringLiteral("General")).readEntry("ColorScheme", QString());
    QStringList folders{dir + QStringLiteral("/contents/images")};
    if (scheme.contains(QLatin1String("dark"), Qt::CaseInsensitive)) folders.prepend(dir + QStringLiteral("/contents/images_dark"));
    for (const QString &folder : folders) {
        QString best;
        qint64 bestArea = -1;
        const qint64 want = qint64(screen.width()) * screen.height();
        for (const QString &f : QDir(folder).entryList(QDir::Files, QDir::Name)) {
            const QStringList wh = QFileInfo(f).completeBaseName().split(QLatin1Char('x'));
            if (wh.size() != 2) continue;
            const QSize s(wh[0].toInt(), wh[1].toInt());
            if (s == screen) return QUrl::fromLocalFile(folder + QLatin1Char('/') + f).toString();
            // the screen's orientation only (a portrait picture cropped to a landscape screen is a close-up)
            if (s.isEmpty() || (s.width() >= s.height()) != (screen.width() >= screen.height())) continue;
            // the smallest one that still covers the screen (landscape), else the biggest
            const qint64 area = qint64(s.width()) * s.height();
            const bool covers = s.width() >= screen.width() && s.height() >= screen.height();
            const bool bestCovers = !best.isEmpty() && bestArea >= want;
            if (best.isEmpty() || (covers && (!bestCovers || area < bestArea)) || (!covers && !bestCovers && area > bestArea)) {
                best = f;
                bestArea = area;
            }
        }
        if (!best.isEmpty()) return QUrl::fromLocalFile(folder + QLatin1Char('/') + best).toString();
    }
    return {};
}

QString LaunchpadHost::wallpaperUrl() const
{
    // the desktop picture of the first screen (the widget asked its containment; the config says the same). A
    // missing file shows Plasma's default wallpaper on the desktop, so here too.
    KConfig config(QStringLiteral("plasma-org.kde.plasma.desktop-appletsrc"), KConfig::SimpleConfig);
    KConfigGroup containments(&config, QStringLiteral("Containments"));
    QString any;
    for (const QString &id : containments.groupList()) {
        KConfigGroup c = containments.group(id);
        if (c.readEntry("plugin") == QLatin1String("org.kde.panel")) continue;
        const QString image = c.group(QStringLiteral("Wallpaper")).group(QStringLiteral("org.kde.image"))
                                  .group(QStringLiteral("General")).readEntry("Image", QString());
        if (image.isEmpty()) continue;
        if (c.readEntry("lastScreen", -1) == 0) {
            any = image;
            break;
        }
        if (any.isEmpty()) any = image;
    }
    const QSize screen = QGuiApplication::primaryScreen() ? QGuiApplication::primaryScreen()->size() : QSize(1280, 800);
    const QString path = any.startsWith(QLatin1String("file://")) ? QUrl(any).toLocalFile() : any;
    if (!path.isEmpty() && QFileInfo(path).isDir()) return packagePicture(path, screen);
    if (!path.isEmpty() && QFileInfo(path).isFile()) return QUrl::fromLocalFile(path).toString();
    // Plasma's image wallpaper falls back to its "Next" package (Flow today)
    const QString next = packagePicture(QStringLiteral("/usr/share/wallpapers/Next"), screen);
    return next.isEmpty() ? packagePicture(QStringLiteral("/usr/share/wallpapers/Default"), screen) : next;
}

QString LaunchpadHost::art(const QString &name) const
{
    if (m_skin != QLatin1String("mountainlion")) return {};
    const QString own = QStandardPaths::locate(QStandardPaths::GenericDataLocation, QStringLiteral("macdock/art/") + name);
    if (!own.isEmpty()) return QUrl::fromLocalFile(own).toString();
    const QString lib = QDir::homePath() + QStringLiteral("/Claude/Software Projects/skeuo-library/assets/curated/macos-10.8.5/");
    QString path;
    if (name == QLatin1String("closebox.png"))
        path = lib + QStringLiteral("by-app/Dock/System~Library~CoreServices~Dock.app~Contents~Resources~closebox@2x.png");
    else if (name == QLatin1String("linen.png"))
        path = lib + QStringLiteral("textures/linen/System~Library~CoreServices~NotificationCenter.app~Contents~Resources~linen.tiff~1-256x256.png");
    return !path.isEmpty() && QFileInfo::exists(path) ? QUrl::fromLocalFile(path).toString() : QString();
}

QVariantMap LaunchpadHost::tableSkin() const
{
    QVariantMap out{{QStringLiteral("wood"), QStringLiteral("qrc:/art/pear/wood-walnut@2x.png")},
                    {QStringLiteral("woodTiled"), true},
                    {QStringLiteral("felt"), QStringLiteral("qrc:/art/pear/felt-green@2x.png")},
                    {QStringLiteral("feltTiled"), true}};
    QFile f(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/macdock/skin.json"));
    if (!f.open(QIODevice::ReadOnly)) return out;
    const QVariantMap skin = QJsonDocument::fromJson(f.readAll()).toVariant().toMap();
    const QString materials = QDir(QStandardPaths::writableLocation(QStandardPaths::GenericDataLocation)
                                   + QStringLiteral("/atelier/materials")).canonicalPath();
    auto part = [&](const QString &key, const QString &name) {
        const QString path = skin.value(key).toString();
        const QFileInfo fi(path);
        if (path.isEmpty() || !fi.isFile()) return;
        out[name] = QUrl::fromLocalFile(fi.absoluteFilePath()).toString();
        out[name + QStringLiteral("Tiled")] = !materials.isEmpty() && fi.canonicalPath() == materials;
    };
    part(QStringLiteral("table-wood"), QStringLiteral("wood"));
    part(QStringLiteral("table-felt"), QStringLiteral("felt"));
    return out;
}

static void collectTouchpad(const KConfigGroup &group, QVariantMap &out)
{
    const QString name = group.name().toLower();
    const bool touchpad = name.contains(QLatin1String("touchpad")) || name.contains(QLatin1String("trackpad"))
        || name.contains(QLatin1String("bcm5974")) || name.contains(QLatin1String("synaptics")) || name.contains(QLatin1String("elan"));
    if (touchpad) {
        if (group.hasKey("ScrollFactor")) out[QStringLiteral("scrollFactor")] = group.readEntry("ScrollFactor", 1.0);
        if (group.hasKey("NaturalScroll")) {
            out[QStringLiteral("natural")] = group.readEntry("NaturalScroll", false);
            out[QStringLiteral("naturalSet")] = true;
        }
    }
    for (const QString &sub : group.groupList()) collectTouchpad(group.group(sub), out);
}

QVariantMap LaunchpadHost::touchpadSettings() const
{
    QVariantMap out{{QStringLiteral("scrollFactor"), 1.0}, {QStringLiteral("natural"), false}, {QStringLiteral("naturalSet"), false}};
    KConfig config(QStringLiteral("kcminputrc"), KConfig::SimpleConfig);
    collectTouchpad(KConfigGroup(&config, QStringLiteral("Libinput")), out);
    return out;
}

void LaunchpadHost::popupMenu(const QVariantList &items, qreal x, qreal y)
{
    if (m_menu) m_menu->close();
    auto *menu = new QMenu;
    menu->setAttribute(Qt::WA_DeleteOnClose);
    for (int i = 0; i < items.size(); ++i) {
        const QVariantMap item = items.at(i).toMap();
        if (item.value(QStringLiteral("separator")).toBool() || item.value(QStringLiteral("type")) == QLatin1String("separator")) {
            menu->addSeparator();
            continue;
        }
        if (item.value(QStringLiteral("title")).toBool() || item.value(QStringLiteral("type")) == QLatin1String("title")) {
            menu->addSection(item.value(QStringLiteral("text")).toString());
            continue;
        }
        QAction *a = menu->addAction(QIcon::fromTheme(item.value(QStringLiteral("icon")).toString()),
                                     item.value(QStringLiteral("text")).toString());
        a->setEnabled(item.value(QStringLiteral("enabled"), true).toBool());
        if (item.value(QStringLiteral("checkable")).toBool()) {
            a->setCheckable(true);
            a->setChecked(item.value(QStringLiteral("checked")).toBool());
        }
        connect(a, &QAction::triggered, this, [this, i] { Q_EMIT menuChosen(i); });
    }
    connect(menu, &QObject::destroyed, this, [this] {
        Q_EMIT menuOpenChanged();
        Q_EMIT menuClosed();
    });
    m_menu = menu;
    menu->winId();
    if (menu->windowHandle() && m_window) menu->windowHandle()->setTransientParent(m_window);
    menu->popup(m_window ? m_window->mapToGlobal(QPoint(qRound(x), qRound(y))) : QPoint(qRound(x), qRound(y)));
    Q_EMIT menuOpenChanged();
}
