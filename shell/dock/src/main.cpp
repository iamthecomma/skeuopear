// macdock — the standalone Dock of the Mountain Lion / Pearluminium desktop (fedora-mac-desktop).
// One small program: a layer-shell surface on the left edge (dockwindow), the windows and launches from KWin's
// Wayland protocols (windowtracker), the app places (dockmodel), Downloads + Trash (folderwatch), drawn in QML.
#include <KConfig>
#include <KConfigGroup>
#include <QApplication>
#include <QCommandLineParser>
#include <QFont>
#include <QIcon>
#include <QPainter>
#include <QQmlContext>
#include <QQmlEngine>

#include "chipprovider.h"
#include "dockmodel.h"
#include "dockwindow.h"
#include "folderwatch.h"
#include "iconprovider.h"
#include "deleteprogress.h"
#include <QQmlPropertyMap>
#include "launchpadhost.h"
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
    // --chip-sheet OUT.png FELT.png ICON...: the Launchpad chips of these icons on the felt, one sheet (tools, reviews)
    if (argc > 4 && qstrcmp(argv[1], "--chip-sheet") == 0) {
        qputenv("QT_QPA_PLATFORM", "offscreen");
        if (!qEnvironmentVariableIsSet("QT_QPA_PLATFORMTHEME")) qputenv("QT_QPA_PLATFORMTHEME", "kde");   // KDE's icon lookup
        QGuiApplication gui(argc, argv);
        if (qEnvironmentVariableIsSet("ICONTHEME")) QIcon::setThemeName(qEnvironmentVariable("ICONTHEME"));
        const int chip = qEnvironmentVariableIntValue("CHIP") > 0 ? qEnvironmentVariableIntValue("CHIP") : 96;
        const int px = qRound(chip * ChipProvider::Canvas), cell = chip + 46, cols = 8;
        const int n = argc - 4, rows = (n + cols - 1) / cols;
        QImage sheet(cols * cell + 20, rows * cell + 20, QImage::Format_ARGB32_Premultiplied);
        QPainter p(&sheet);
        p.fillRect(sheet.rect(), QBrush(QImage(QString::fromLocal8Bit(argv[3]))));
        p.setFont(QFont(QStringLiteral("Inter"), 9));
        for (int i = 0; i < n; ++i) {
            const QString name = QString::fromLocal8Bit(argv[4 + i]);
            const QPoint at(10 + (i % cols) * cell + cell / 2, 10 + (i / cols) * cell + chip / 2 + 8);
            p.drawImage(at - QPoint(px / 2, px / 2), ChipProvider::render(name, px));
            p.setPen(QColor(0, 0, 0, 160));
            p.drawText(QRect(at.x() - cell / 2, at.y() + chip / 2 + 7, cell, 16), Qt::AlignCenter, name.section(QLatin1Char('/'), -1));
            p.setPen(Qt::white);
            p.drawText(QRect(at.x() - cell / 2, at.y() + chip / 2 + 6, cell, 16), Qt::AlignCenter, name.section(QLatin1Char('/'), -1));
        }
        p.end();
        return sheet.save(QString::fromLocal8Bit(argv[2])) ? 0 : 1;
    }
    // the Dock is a Wayland layer; it means nothing on X11
    qputenv("QT_QPA_PLATFORM", "wayland");
    QApplication app(argc, argv);
    app.setApplicationName(QStringLiteral("macdock"));
    app.setOrganizationName(QStringLiteral("fedora-mountain-lion"));
    app.setOrganizationDomain(QStringLiteral("fedoramountainlion.org"));
    app.setApplicationDisplayName(QStringLiteral("Dock"));
    app.setApplicationVersion(QStringLiteral(MACDOCK_VERSION));
    app.setDesktopFileName(QStringLiteral("org.fedoramountainlion.macdock"));
    app.setQuitOnLastWindowClosed(false);

    QCommandLineParser args;
    args.addHelpOption();
    args.addVersionOption();
    QCommandLineOption skinOpt(QStringLiteral("skin"), QStringLiteral("mountainlion or pearluminium"), QStringLiteral("skin"));
    args.addOption(skinOpt);
    QCommandLineOption edgeOpt(QStringLiteral("edge"), QStringLiteral("left (default), right or bottom; else macdockrc [General] edge"),
                               QStringLiteral("edge"));
    args.addOption(edgeOpt);
    args.process(app);

    // 49 px: the Plasma Dock's own thickness (plasmashellrc), so windows keep their places when it is replaced
    constexpr int Thickness = 49;
    // room to the Dock's right for the name labels, notices and the Downloads stack, inside the same surface so
    // they animate in the same frames as the Dock (the surface never resizes; clicks pass where nothing is drawn)
    constexpr int Width = Thickness + 560;

    WindowTracker tracker;
    QString edge = args.value(edgeOpt);
    if (edge.isEmpty()) edge = KConfig(QStringLiteral("macdockrc")).group(QStringLiteral("General")).readEntry("edge", QStringLiteral("left"));
    DockWindow window(Thickness, Width, edge);
    DockModel model(&tracker, &window);
    FolderWatch downloads, trash;
    downloads.setProperty("limit", 30);
    downloads.setPath(FolderWatch::standardPath(QStringLiteral("downloads")));
    trash.setPath(FolderWatch::standardPath(QStringLiteral("trash")));

    window.engine()->addImageProvider(QStringLiteral("icon"), new IconProvider);
    window.engine()->addImageProvider(QStringLiteral("thumb"), new ThumbProvider);
    window.engine()->addImageProvider(QStringLiteral("chip"), new ChipProvider);
    QQmlContext *ctx = window.rootContext();
    ctx->setContextProperty(QStringLiteral("dockModel"), &model);
    ctx->setContextProperty(QStringLiteral("dockWindow"), &window);
    ctx->setContextProperty(QStringLiteral("downloads"), &downloads);
    ctx->setContextProperty(QStringLiteral("trash"), &trash);
    // values both windows share (same QML engine): where the Dock's Launchpad icon is on screen, for the fly-out
    QQmlPropertyMap shared;
    shared.insert(QStringLiteral("launchpadX"), -1);
    shared.insert(QStringLiteral("launchpadY"), -1);
    ctx->setContextProperty(QStringLiteral("shared"), &shared);
    DeleteProgress deleter;
    ctx->setContextProperty(QStringLiteral("deleter"), &deleter);
    QString skin = args.value(skinOpt);
    if (skin.isEmpty()) {
        // the global theme picks the skin: Pearluminium (and its old id, Pear Aluminium) or Mountain Lion
        const QString lnf = KConfig(QStringLiteral("kdeglobals")).group(QStringLiteral("KDE")).readEntry("LookAndFeelPackage").toLower();
        skin = (lnf.contains(QLatin1String("pear")) || lnf.contains(QLatin1String("aluminium"))) ? QStringLiteral("pearluminium")
                                                                                               : QStringLiteral("mountainlion");
    }
    ctx->setContextProperty(QStringLiteral("skinName"), skin);
    ctx->setContextProperty(QStringLiteral("dumpPositions"), qEnvironmentVariableIsSet("MACDOCK_DUMP"));
    window.setSource(QUrl(QStringLiteral("qrc:/qml/Main.qml")));
    if (window.status() == QQuickView::Error) return 1;
    window.show();

    // Launchpad lives in the Dock: made now (hidden) so its first opening is as quick as every other
    LaunchpadHost launchpad(window.engine(), &model, skin);
    if (launchpad.load()) model.setLaunchpadToggle([&launchpad] { launchpad.toggle(); });
    return app.exec();
}
