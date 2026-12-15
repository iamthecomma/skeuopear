// SPDX-License-Identifier: GPL-3.0-or-later
// skeuopear-desktop — desktop icons in a column from the top right + Quick Look (Space) as a dark panel without a
// title bar. Dark only. Test hook: --shot OUT.png [--select NAME] [--no-layer-shell] grabs both surfaces and quits.
#include "desktopicons.h"
#include "quicklook.h"

#include <KConfig>
#include <KConfigGroup>
#include <QApplication>
#include <QCommandLineParser>
#include <QDBusConnection>
#include <QDir>
#include <QFileInfo>
#include <QStandardPaths>
#include <QTimer>
#include <utility>

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    app.setApplicationName(QStringLiteral("skeuopear-desktop"));
    app.setApplicationVersion(QStringLiteral(SKEUOPEAR_DESKTOP_VERSION));
    app.setDesktopFileName(QStringLiteral("skeuopear-desktop"));
    app.setQuitOnLastWindowClosed(false);

    KConfig config(QStringLiteral("skeuopear-desktoprc"), KConfig::SimpleConfig);
    const KConfigGroup general(&config, QStringLiteral("General")); // Folder=, TopMargin=, RightMargin=
    QCommandLineParser cli;
    cli.addHelpOption();
    cli.addVersionOption();
    const QCommandLineOption dirOpt(QStringLiteral("dir"), QStringLiteral("Folder shown on the desktop (default ~/Desktop)."), QStringLiteral("path"));
    const QCommandLineOption topOpt(QStringLiteral("top-margin"), QStringLiteral("Space kept for the menu bar (px)."), QStringLiteral("px"));
    const QCommandLineOption rightOpt(QStringLiteral("right-margin"), QStringLiteral("Space kept at the right edge (px)."), QStringLiteral("px"));
    const QCommandLineOption plainOpt(QStringLiteral("no-layer-shell"), QStringLiteral("Plain windows (offscreen tests)."));
    const QCommandLineOption shotOpt(QStringLiteral("shot"), QStringLiteral("Save OUT-icons.png + OUT-quicklook.png, then quit."), QStringLiteral("OUT.png"));
    const QCommandLineOption selectOpt(QStringLiteral("select"), QStringLiteral("File the shot previews (default: the first icon)."), QStringLiteral("name"));
    cli.addOptions({dirOpt, topOpt, rightOpt, plainOpt, shotOpt, selectOpt});
    cli.process(app);

    DesktopIcons::Options opt;
    const QString desktop = QStandardPaths::writableLocation(QStandardPaths::DesktopLocation);
    opt.dir = QUrl::fromLocalFile(QDir(cli.isSet(dirOpt) ? cli.value(dirOpt) : general.readEntry("Folder", desktop)).absolutePath());
    opt.topMargin = cli.isSet(topOpt) ? cli.value(topOpt).toInt() : general.readEntry("TopMargin", 30);
    opt.rightMargin = cli.isSet(rightOpt) ? cli.value(rightOpt).toInt() : general.readEntry("RightMargin", 0);
    opt.layerShell = !cli.isSet(plainOpt) && QGuiApplication::platformName().startsWith(QLatin1String("wayland"));

    QuickLookPanel quickLook(opt.layerShell);
    DesktopIcons icons(opt, &quickLook);
    icons.show();

    const QString shot = cli.value(shotOpt);
    if (shot.isEmpty()) {
        auto bus = QDBusConnection::sessionBus();
        if (!bus.registerService(QStringLiteral("org.skeuopear.Desktop")))
            qWarning("skeuopear-desktop: org.skeuopear.Desktop is taken (another instance?)");
        bus.registerObject(QStringLiteral("/Desktop"), new DesktopDBus(&quickLook), QDBusConnection::ExportScriptableSlots);
        return app.exec();
    }

    // --shot: folder loaded -> 1.5 s -> select + open Quick Look (no animation) -> 0.8 s for previews -> grab both -> quit.
    const QFileInfo out(shot);
    const QString base = out.dir().filePath(out.completeBaseName());
    const QString select = cli.value(selectOpt);
    bool started = false;
    auto run = [&] {
        if (std::exchange(started, true))
            return;
        QTimer::singleShot(1500, &app, [&] {
            if (select.isEmpty() || !icons.selectByName(select))
                icons.selectFirst();
            icons.toggleQuickLook(false);
            QTimer::singleShot(800, &app, [&] {
                const bool a = icons.grab().save(base + QStringLiteral("-icons.png"));
                const bool b = quickLook.isVisible() && quickLook.grab().save(base + QStringLiteral("-quicklook.png"));
                qInfo("skeuopear-desktop: shot %s-icons.png (%s), %s-quicklook.png (%s)", qPrintable(base), a ? "ok" : "FAILED",
                      qPrintable(base), b ? "ok" : "FAILED (nothing selected?)");
                app.exit(a && b ? 0 : 1);
            });
        });
    };
    QObject::connect(&icons, &DesktopIcons::loaded, &app, run);
    QTimer::singleShot(5000, &app, run); // empty or missing folder: shoot anyway
    return app.exec();
}
