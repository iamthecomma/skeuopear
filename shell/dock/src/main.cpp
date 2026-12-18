// macdock — the standalone Dock of the Skeuopear / Pearluminium desktop (from fedora-mac-desktop).
// One small program: a layer-shell surface on the left edge (dockwindow), the windows and launches from KWin's
// Wayland protocols (windowtracker), the app places (dockmodel), Downloads + Trash (folderwatch), drawn in QML.
#include <KConfig>
#include <KConfigGroup>
#include <KConfigWatcher>
#include <KSharedConfig>
#include <QApplication>
#include <QCommandLineParser>
#include <QQmlContext>
#include <QQmlEngine>

#include "dockmodel.h"
#include "dockwindow.h"
#include "folderwatch.h"
#include "iconprovider.h"
#include "deleteprogress.h"
#include <QQmlPropertyMap>
#include "launchpadhost.h"
#include "skinoverlay.h"
#include "windowtracker.h"

int main(int argc, char **argv)
{
    // --import: write the Plasma Dock's launchers into macdockrc (if it has none yet), print them and quit
    if (argc > 1 && qstrcmp(argv[1], "--import") == 0) {
        QCoreApplication core(argc, argv);
        KConfig rc(QStringLiteral("macdockrc"));
        KConfigGroup g = rc.group(QStringLiteral("General"));
        if (!g.hasKey("launchers")) {
            g.writeEntry("launchers", DockModel::importFromPlasma());
            g.writeEntry("importedFrom", QStringLiteral("plasma-org.kde.plasma.desktop-appletsrc"));
            g.sync();
        }
        LaunchpadHost::importFromWidget();
        for (const QString &id : g.readEntry("launchers", QStringList())) printf("%s\n", qPrintable(id));
        return 0;
    }
    // the Dock is a Wayland layer; it means nothing on X11
    qputenv("QT_QPA_PLATFORM", "wayland");
    QApplication app(argc, argv);
    app.setApplicationName(QStringLiteral("macdock"));
    app.setOrganizationName(QStringLiteral("skeuopear"));
    app.setOrganizationDomain(QStringLiteral("skeuopear.org"));
    app.setApplicationDisplayName(QStringLiteral("Dock"));
    app.setApplicationVersion(QStringLiteral(MACDOCK_VERSION));
    app.setDesktopFileName(QStringLiteral("org.skeuopear.macdock"));
    app.setQuitOnLastWindowClosed(false);

    QCommandLineParser args;
    args.addHelpOption();
    args.addVersionOption();
    QCommandLineOption skinOpt(QStringLiteral("skin"), QStringLiteral("skeuopear (default), pearluminium, or an installed skin folder's name (skinoverlay.h)"), QStringLiteral("skin"));
    args.addOption(skinOpt);
    QCommandLineOption edgeOpt(QStringLiteral("edge"), QStringLiteral("left, right or bottom (tests); else skeuopearrc [Dock] Position (left|right, live)"),
                               QStringLiteral("edge"));
    args.addOption(edgeOpt);
    args.process(app);

    // 49 px: the Plasma Dock's own thickness (plasmashellrc), so windows keep their places when it is replaced
    constexpr int Thickness = 49;
    // room to the Dock's right for the name labels, notices and the Downloads stack, inside the same surface so
    // they animate in the same frames as the Dock (clicks pass where nothing is drawn). The most it may take: Main.qml
    // keeps it as narrow as the widest label and widens it only for the stack popup or a drag (DOCK3, GPU per frame)
    constexpr int Width = Thickness + 560;

    WindowTracker tracker;
    QString edge = args.value(edgeOpt);
    const bool edgeFromConfig = edge.isEmpty();
    if (edgeFromConfig) edge = DockWindow::configuredEdge();
    DockWindow window(Thickness, Width, edge);
    // live (Principle 6): Mac Features and the Dock's own menu write skeuopearrc [Dock] Position with Notify
    KConfigWatcher::Ptr settings = KConfigWatcher::create(KSharedConfig::openConfig(QStringLiteral("skeuopearrc")));
    if (edgeFromConfig)
        QObject::connect(settings.data(), &KConfigWatcher::configChanged, &window, [&window](const KConfigGroup &g) {
            if (g.name() == QLatin1String("Dock")) window.setEdge(DockWindow::configuredEdge());
        });
    DockModel model(&tracker, &window);
    FolderWatch downloads, trash;
    downloads.setProperty("limit", 30);
    downloads.setPath(FolderWatch::standardPath(QStringLiteral("downloads")));
    trash.setPath(FolderWatch::standardPath(QStringLiteral("trash")));

    window.engine()->addImageProvider(QStringLiteral("icon"), new IconProvider);
    window.engine()->addImageProvider(QStringLiteral("thumb"), new ThumbProvider);
    QQmlContext *ctx = window.rootContext();
    ctx->setContextProperty(QStringLiteral("dockModel"), &model);
    ctx->setContextProperty(QStringLiteral("dockWindow"), &window);
    ctx->setContextProperty(QStringLiteral("downloads"), &downloads);
    ctx->setContextProperty(QStringLiteral("trash"), &trash);
    // values both windows share (same QML engine): where the Dock's Launchpad icon is on screen, for the fly-out
    QQmlPropertyMap shared;
    shared.insert(QStringLiteral("launchpadX"), -1);
    shared.insert(QStringLiteral("launchpadY"), -1);
    // an app carried from Launchpad over the Dock (KEEP1): LaunchpadWindow.qml overDockAt / Main.qml padDragged
    shared.insert(QStringLiteral("padDrag"), QString());
    shared.insert(QStringLiteral("padOverDock"), false);
    shared.insert(QStringLiteral("padDrop"), QString());
    ctx->setContextProperty(QStringLiteral("shared"), &shared);
    DeleteProgress deleter;
    ctx->setContextProperty(QStringLiteral("deleter"), &deleter);
    // the skin: --skin, macdockrc, an installed skin folder matching the global theme, else Pearluminium or Skeuopear
    const QString skin = SkinOverlays::choose(args.value(skinOpt));
    const SkinOverlay overlay = SkinOverlays::find(skin);
    ctx->setContextProperty(QStringLiteral("skinOverlay"), overlay.toVariant());
    ctx->setContextProperty(QStringLiteral("skinName"), SkinOverlays::baseOf(skin));
    ctx->setContextProperty(QStringLiteral("dumpPositions"), qEnvironmentVariableIsSet("MACDOCK_DUMP"));
    window.setSource(QUrl(QStringLiteral("qrc:/qml/Main.qml")));
    if (window.status() == QQuickView::Error) return 1;
    window.show();

    // Launchpad lives in the Dock: made now (hidden) so its first opening is as quick as every other
    LaunchpadHost launchpad(window.engine(), &model, overlay);
    if (launchpad.load()) model.setLaunchpadToggle([&launchpad] { launchpad.toggle(); });
    return app.exec();
}
