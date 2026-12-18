// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// "Keep in Dock" / "Remove from Dock" in Dolphin's (and every KIO file view's) right-click menu for an app's .desktop
// file: the Applications folder, applications:/, ~/Desktop launchers (KEEP1, user 2026-12-18). Public KIO API: a
// KAbstractFileItemActionPlugin (kf6/kfileitemaction), on by default (Dolphin › Configure › Context Menu lists it).
// It asks the running Dock (macdock) over D-Bus; no Dock on the bus = no item.
#include <KAbstractFileItemActionPlugin>
#include <KConfigGroup>
#include <KDesktopFile>
#include <KFileItem>
#include <KFileItemListProperties>
#include <KPluginFactory>

#include <QAction>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCall>
#include <QIcon>
#include <QWidget>

namespace {
const QString Service = QStringLiteral("org.skeuopear.macdock");
const QString Path = QStringLiteral("/Launchpad");
const QString Iface = QStringLiteral("org.skeuopear.macdock.Launchpad");
}

class MacdockFileItemAction : public KAbstractFileItemActionPlugin
{
    Q_OBJECT
public:
    MacdockFileItemAction(QObject *parent, const QVariantList &)
        : KAbstractFileItemActionPlugin(parent)
    {
    }

    QList<QAction *> actions(const KFileItemListProperties &info, QWidget *parent) override
    {
        const KFileItemList items = info.items();
        if (items.size() != 1) return {};
        const KFileItem &item = items.first();
        const QString path = item.localPath();
        if (path.isEmpty() || !item.isDesktopFile() || !KDesktopFile::isDesktopFile(path)) return {};
        if (KDesktopFile(path).desktopGroup().readEntry("Type") != QLatin1String("Application")) return {};

        QDBusMessage ask = QDBusMessage::createMethodCall(Service, Path, Iface, QStringLiteral("isInDock"));
        ask << path;
        const QDBusMessage reply = QDBusConnection::sessionBus().call(ask, QDBus::Block, 400);
        if (reply.type() != QDBusMessage::ReplyMessage || reply.arguments().isEmpty()) return {};
        const bool inDock = reply.arguments().constFirst().toBool();

        // the Dock's own menu says "Keep in Dock" (dockmodel.cpp Options); Mac Finder has no item, so the pair is ours
        auto *action = new QAction(QIcon::fromTheme(inDock ? QStringLiteral("list-remove") : QStringLiteral("pin")),
                                   inDock ? tr("Remove from Dock") : tr("Keep in Dock"), parent);
        connect(action, &QAction::triggered, this, [path, inDock] {
            QDBusMessage call = QDBusMessage::createMethodCall(Service, Path, Iface, QStringLiteral("keepInDock"));
            call << path << !inDock;
            QDBusConnection::sessionBus().asyncCall(call);
        });
        return {action};
    }
};

K_PLUGIN_CLASS_WITH_JSON(MacdockFileItemAction, "macdockfileitemaction.json")

#include "macdockfileitemaction.moc"
