// macdock — which installed app (.desktop file) a window belongs to.
#pragma once

#include <KService>
#include <QHash>
#include <QString>

class AppResolver
{
public:
    AppResolver();

    // the desktop file id ("org.kde.dolphin") of the app that owns a window, or empty when none matches
    QString desktopIdFor(const QString &appId, const QString &resourceName, quint32 pid);

    // "applications:x.desktop", "file:///…/x.desktop", "preferred://filemanager", "x.desktop", "x" → a service
    static KService::Ptr serviceFor(const QString &entry);
    static QString idOf(const KService::Ptr &service);
    static QString canonicalId(const QString &entry);

    void reload(); // after apps were installed or removed

private:
    static QString fromCgroup(quint32 pid);
    void buildIndex();
    QHash<QString, QString> m_byWmClass;   // lower-case StartupWMClass → id
    QHash<QString, QString> m_byExec;      // lower-case executable basename → id
    QHash<QString, QString> m_byLastPart;  // lower-case last reverse-DNS part of the id → id
    QHash<QString, QString> m_cache;       // appId|resourceName → id (cgroup answers are not cached)
};
