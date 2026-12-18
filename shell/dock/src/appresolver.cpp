#include "appresolver.h"

#include <KApplicationTrader>
#include <KConfigGroup>
#include <KSharedConfig>
#include <QFile>
#include <QFileInfo>
#include <QRegularExpression>
#include <QUrl>

AppResolver::AppResolver()
{
    buildIndex();
}

void AppResolver::reload()
{
    m_byWmClass.clear();
    m_byExec.clear();
    m_byLastPart.clear();
    m_cache.clear();
    buildIndex();
}

QString AppResolver::idOf(const KService::Ptr &service)
{
    if (!service) return {};
    QString id = service->desktopEntryName();
    if (id.isEmpty()) id = QFileInfo(service->entryPath()).completeBaseName();
    return id;
}

// ONE Dock id per app (KEEP1b 2026-12-18, "two Dock icons when opening Firefox"): a pin saved as the full path of an
// installed app's .desktop file (/usr/share/applications/org.mozilla.firefox.desktop, from a drag of that file) never
// equalled the id a running window resolves to (desktopIdFor -> org.mozilla.firefox), so the window got a 2nd icon.
// A path or file URL whose file name is an installed menu entry becomes that entry's id; any other path (a .desktop
// file outside the menu) stays a path. Bare ids are returned without ".desktop".
QString AppResolver::canonicalId(const QString &entry)
{
    QString e = entry.trimmed();
    if (e.startsWith(QLatin1String("file://"))) e = QUrl(e).toLocalFile();
    if (e.startsWith(QLatin1String("applications:"))) e = e.mid(13);
    if (e.startsWith(QLatin1Char('/'))) {
        const QString name = QFileInfo(e).fileName();
        const KService::Ptr menu = KService::serviceByStorageId(name);
        if (!menu || !menu->isApplication()) return e;
        e = name;
    }
    if (e.endsWith(QLatin1String(".desktop"))) e.chop(8);
    return e;
}

void AppResolver::buildIndex()
{
    const auto all = KApplicationTrader::query([](const KService::Ptr &) { return true; });
    for (const auto &s : all) {
        const QString id = idOf(s);
        const QString wm = s->property<QString>(QStringLiteral("StartupWMClass")).toLower();
        if (!wm.isEmpty() && !m_byWmClass.contains(wm)) m_byWmClass.insert(wm, id);
        const QString exec = s->exec().section(QLatin1Char(' '), 0, 0);
        const QString base = QFileInfo(exec).fileName().toLower();
        if (!base.isEmpty() && base != QLatin1String("flatpak") && base != QLatin1String("env")
            && !m_byExec.contains(base) && !s->noDisplay()) {
            m_byExec.insert(base, id);
        }
        const QString last = id.section(QLatin1Char('.'), -1).toLower();
        if (!last.isEmpty() && !m_byLastPart.contains(last) && !s->noDisplay()) m_byLastPart.insert(last, id);
    }
}

KService::Ptr AppResolver::serviceFor(const QString &entryIn)
{
    QString entry = entryIn.trimmed();
    if (entry.isEmpty()) return {};
    if (entry == QLatin1String("preferred://filemanager")) {
        auto s = KApplicationTrader::preferredService(QStringLiteral("inode/directory"));
        return s ? s : KService::serviceByDesktopName(QStringLiteral("org.kde.dolphin"));
    }
    if (entry == QLatin1String("preferred://browser")) {
        return KApplicationTrader::preferredService(QStringLiteral("x-scheme-handler/https"));
    }
    if (entry.startsWith(QLatin1String("applications:"))) entry = entry.mid(13);
    if (entry.startsWith(QLatin1String("file://"))) {
        const QString path = QUrl(entry).toLocalFile();
        if (QFile::exists(path)) return KService::Ptr(new KService(path));
        entry = QFileInfo(path).fileName();
    }
    if (entry.startsWith(QLatin1Char('/')) && QFile::exists(entry)) return KService::Ptr(new KService(entry));
    if (entry.endsWith(QLatin1String(".desktop"))) entry.chop(8);
    if (auto s = KService::serviceByDesktopName(entry)) return s;
    return KService::serviceByStorageId(entry);
}

// systemd names every launched app's unit after its desktop id (XDG/systemd convention used by KIO, Plasma and
// flatpak): app-[<launcher>-]<id>[@<random>].service or app-[<launcher>-]<id>-<random>.scope, '-' inside the id
// escaped as \x2d.
QString AppResolver::fromCgroup(quint32 pid)
{
    if (!pid) return {};
    QFile f(QStringLiteral("/proc/%1/cgroup").arg(pid));
    if (!f.open(QIODevice::ReadOnly)) return {};
    const QString unit = QString::fromUtf8(f.readAll()).trimmed().section(QLatin1Char('/'), -1);
    if (!unit.startsWith(QLatin1String("app-"))) return {};
    QString name = unit;
    QStringList parts;
    if (name.endsWith(QLatin1String(".scope"))) {
        name.chop(6);
        parts = name.split(QLatin1Char('-'));
        if (parts.size() < 3) return {};
        parts.removeLast(); // random
    } else if (name.endsWith(QLatin1String(".service"))) {
        name.chop(8);
        name = name.section(QLatin1Char('@'), 0, 0);
        parts = name.split(QLatin1Char('-'));
        if (parts.size() < 2) return {};
    } else {
        return {};
    }
    parts.removeFirst(); // "app"
    QString id = parts.last();
    id.replace(QLatin1String("\\x2d"), QLatin1String("-"));
    if (KService::serviceByDesktopName(id)) return id;
    return {};
}

QString AppResolver::desktopIdFor(const QString &appId, const QString &resourceName, quint32 pid)
{
    const QString key = appId + QLatin1Char('|') + resourceName;
    if (auto it = m_cache.constFind(key); it != m_cache.constEnd()) return *it;

    auto remember = [&](const QString &id) {
        m_cache.insert(key, id);
        return id;
    };
    for (const QString &cand : {appId, resourceName}) {
        if (cand.isEmpty()) continue;
        QString c = cand;
        if (c.endsWith(QLatin1String(".desktop"))) c.chop(8);
        if (auto s = KService::serviceByDesktopName(c)) return remember(idOf(s));
        if (auto s = KService::serviceByDesktopName(c.toLower())) return remember(idOf(s));
        const QString low = c.toLower();
        if (auto it = m_byWmClass.constFind(low); it != m_byWmClass.constEnd()) return remember(*it);
        if (auto it = m_byLastPart.constFind(low); it != m_byLastPart.constEnd()) return remember(*it);
        if (auto it = m_byExec.constFind(low); it != m_byExec.constEnd()) return remember(*it);
    }
    // last resort: the systemd unit the process runs in (not cached: per process)
    return fromCgroup(pid);
}
