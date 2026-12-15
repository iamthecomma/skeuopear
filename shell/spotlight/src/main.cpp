// SPDX-License-Identifier: GPL-3.0-or-later
// skeuopear-search: Spotlight for the skeuopear desktop. One resident process; Meta+Space toggles.
//   skeuopear-search                       run resident (or toggle the running instance)
//   skeuopear-search --shot OUT.png QUERY  show QUERY, wait for matches to settle, save a grab, quit
//   skeuopear-search --no-layer-shell      plain frameless window (offscreen / X11 tests)
#include "searchwindow.h"

#include <KGlobalAccel>

#include <QAction>
#include <QApplication>
#include <QCommandLineParser>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QTimer>

using namespace Qt::StringLiterals;

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    app.setApplicationName(u"skeuopear-search"_s);
    app.setApplicationDisplayName(u"Spotlight Search"_s);
    app.setDesktopFileName(u"skeuopear-search"_s);
    app.setQuitOnLastWindowClosed(false);

    QCommandLineParser cli;
    cli.setApplicationDescription(u"Spotlight search window on KRunner"_s);
    cli.addHelpOption();
    const QCommandLineOption shotOpt(u"shot"_s, u"Show QUERY, wait for matches, save a grab to OUT.png and quit."_s, u"OUT.png"_s);
    const QCommandLineOption plainOpt(u"no-layer-shell"_s, u"Plain frameless window instead of a layer-shell surface."_s);
    cli.addOptions({shotOpt, plainOpt});
    cli.addPositionalArgument(u"query"_s, u"Search text (with --shot)."_s, u"[QUERY]"_s);
    cli.process(app);

    const QString service = u"org.skeuopear.Search"_s;
    const bool shot = cli.isSet(shotOpt);
    const bool layerShell = !cli.isSet(plainOpt) && QGuiApplication::platformName() == u"wayland";

    SearchWindow window(layerShell);

    if (shot) {
        const QString out = cli.value(shotOpt);
        window.setShotMode(true);   // focus loss must not hide it while we wait
        QObject::connect(&window, &SearchWindow::settled, &app, [&] {
            QApplication::exit(window.grab().save(out, "PNG") ? 0 : 1);
        });
        QTimer::singleShot(10000, &app, [] { QApplication::exit(2); });   // hard cap
        QTimer::singleShot(0, &window, [&] { window.Query(cli.positionalArguments().join(u' ')); });
        return app.exec();
    }

    // single instance: a second launch toggles the resident one
    QDBusConnection bus = QDBusConnection::sessionBus();
    if (!bus.registerService(service)) {
        bus.call(QDBusMessage::createMethodCall(service, u"/Search"_s, service, u"Toggle"_s));
        return 0;
    }
    bus.registerObject(u"/Search"_s, &window, QDBusConnection::ExportScriptableSlots);

    auto *toggle = new QAction(u"Toggle Spotlight Search"_s, &app);
    toggle->setObjectName(u"toggle"_s);
    toggle->setProperty("componentName", u"skeuopear-search"_s);
    toggle->setProperty("componentDisplayName", u"Spotlight Search"_s);
    const QList<QKeySequence> metaSpace{QKeySequence(Qt::META | Qt::Key_Space)};
    KGlobalAccel::self()->setDefaultShortcut(toggle, metaSpace);
    if (!KGlobalAccel::self()->setShortcut(toggle, metaSpace))
        qWarning("skeuopear-search: could not register Meta+Space (taken by another component?)");
    QObject::connect(toggle, &QAction::triggered, &window, &SearchWindow::Toggle);

    return app.exec();
}
