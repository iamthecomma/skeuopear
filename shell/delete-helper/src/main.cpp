// SPDX-License-Identifier: GPL-3.0-or-later
// skeuopear-delete: background Trash/Delete for Plasma.
//   --daemon            own org.skeuopear.Delete on the session bus and run the queue
//   --trash FILE...     hand FILEs to the daemon (D-Bus activation starts it), exit at once
//   --delete FILE...    same, but delete permanently
//   --status            print the daemon's Status() and exit
#include "daemon.h"

#include <KLocalizedString>

#include <QCommandLineParser>
#include <QCoreApplication>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusReply>
#include <QDir>

#include <cstdio>

namespace
{
QString str(const char *latin1)
{
    return QString::fromLatin1(latin1);
}

int runDaemon()
{
    QDBusConnection bus = QDBusConnection::sessionBus();
    if (!bus.isConnected()) {
        std::fprintf(stderr, "skeuopear-delete: no session bus\n");
        return 1;
    }
    DeleteDaemon daemon;
    // Object first, then the name, so an activating caller never sees a name without the object.
    if (!bus.registerObject(str(kPath), &daemon, QDBusConnection::ExportScriptableContents)) {
        std::fprintf(stderr, "skeuopear-delete: cannot register %s\n", kPath);
        return 1;
    }
    if (!bus.registerService(str(kService))) {
        std::fprintf(stderr, "skeuopear-delete: %s already owned (daemon running?)\n", kService);
        return 1;
    }
    return QCoreApplication::exec();
}

QDBusMessage call(const QString &method, const QVariantList &args, int timeoutMs)
{
    QDBusMessage msg = QDBusMessage::createMethodCall(str(kService), str(kPath), str(kInterface), method);
    msg.setArguments(args);
    msg.setAutoStartService(true);
    return QDBusConnection::sessionBus().call(msg, QDBus::Block, timeoutMs);
}

int runClient(const QString &method, const QStringList &files)
{
    QStringList urls;
    for (const QString &f : files) {
        const QUrl u = QUrl::fromUserInput(f, QDir::currentPath(), QUrl::AssumeLocalFile);
        if (u.isValid()) {
            urls.append(u.toString(QUrl::FullyEncoded));
        }
    }
    if (urls.isEmpty()) {
        std::fprintf(stderr, "skeuopear-delete: nothing to do\n");
        return 2;
    }
    // The daemon only queues and replies; the wait is the D-Bus round trip (+ activation if not running).
    const QDBusMessage reply = call(method, QVariantList{QVariant(urls)}, 25000);
    if (reply.type() != QDBusMessage::ReplyMessage) {
        std::fprintf(stderr, "skeuopear-delete: %s\n", qPrintable(reply.errorMessage()));
        return 1;
    }
    std::printf("%u\n", reply.arguments().value(0).toUInt());
    return 0;
}

int runStatus()
{
    const QDBusReply<QVariantMap> reply(call(QStringLiteral("Status"), QVariantList(), 5000));
    if (!reply.isValid()) {
        std::fprintf(stderr, "skeuopear-delete: %s\n", qPrintable(reply.error().message()));
        return 1;
    }
    const QVariantMap m = reply.value();
    std::printf("active=%d fraction=%.3f items=%u\n",
                m.value(QStringLiteral("active")).toBool() ? 1 : 0,
                m.value(QStringLiteral("fraction")).toDouble(),
                m.value(QStringLiteral("items")).toUInt());
    return 0;
}
} // namespace

int main(int argc, char **argv)
{
    // QCoreApplication on purpose: a daemon tied to the Wayland display would die with the compositor.
    QCoreApplication app(argc, argv);
    // KIO jobs hold a QEventLoopLocker: with the quit lock on, the end of the first job quit the daemon (exit 0, no
    // "idle" line; R1I3 test). It quits only through its own idle timer.
    app.setQuitLockEnabled(false);
    QCoreApplication::setApplicationName(QStringLiteral("skeuopear-delete"));
    QCoreApplication::setApplicationVersion(QStringLiteral("0.1"));
    KLocalizedString::setApplicationDomain("skeuopear-delete");

    QCommandLineParser parser;
    parser.setApplicationDescription(QStringLiteral("Move files to the Trash or delete them in the background."));
    parser.addHelpOption();
    parser.addVersionOption();
    const QCommandLineOption daemonOpt(QStringLiteral("daemon"), QStringLiteral("Run the D-Bus service."));
    const QCommandLineOption trashOpt(QStringLiteral("trash"), QStringLiteral("Move FILEs to the Trash."));
    const QCommandLineOption deleteOpt(QStringLiteral("delete"), QStringLiteral("Delete FILEs permanently."));
    const QCommandLineOption statusOpt(QStringLiteral("status"), QStringLiteral("Print the daemon status."));
    parser.addOptions({daemonOpt, trashOpt, deleteOpt, statusOpt});
    parser.addPositionalArgument(QStringLiteral("files"), QStringLiteral("Files for --trash / --delete."), QStringLiteral("[FILE...]"));
    parser.process(app);

    if (parser.isSet(daemonOpt)) {
        return runDaemon();
    }
    if (parser.isSet(statusOpt)) {
        return runStatus();
    }
    if (parser.isSet(trashOpt) != parser.isSet(deleteOpt)) {
        return runClient(parser.isSet(trashOpt) ? QStringLiteral("Trash") : QStringLiteral("Delete"), parser.positionalArguments());
    }
    parser.showHelp(2);
}
