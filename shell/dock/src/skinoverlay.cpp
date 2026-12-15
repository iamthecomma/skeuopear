#include "skinoverlay.h"

#include <KConfig>
#include <KConfigGroup>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QJsonDocument>
#include <QStandardPaths>
#include <QUrl>

namespace {
const QStringList CodeSkins{QStringLiteral("skeuopear"), QStringLiteral("pearluminium")};

SkinOverlay read(const QString &skinDir)
{
    SkinOverlay s;
    QFile f(skinDir + QStringLiteral("/dock/dock.json"));
    if (!f.open(QIODevice::ReadOnly)) return s;
    const QVariantMap m = QJsonDocument::fromJson(f.readAll()).toVariant().toMap();
    if (m.isEmpty()) return s;
    s.dir = QFileInfo(f.fileName()).absolutePath();
    s.name = m.value(QStringLiteral("name"), QFileInfo(skinDir).fileName()).toString();
    s.base = m.value(QStringLiteral("base")).toString();
    if (!CodeSkins.contains(s.base)) s.base = CodeSkins.first();
    s.lookAndFeel = m.value(QStringLiteral("lookAndFeel")).toStringList();
    s.colors = m.value(QStringLiteral("colors")).toMap();
    s.numbers = m.value(QStringLiteral("numbers")).toMap();
    s.art = m.value(QStringLiteral("art")).toMap();
    const QVariantMap ids = m.value(QStringLiteral("renamedIds")).toMap();
    for (auto it = ids.cbegin(); it != ids.cend(); ++it) s.renamedIds.insert(it.key(), it.value().toString());
    s.launchpadShare = m.value(QStringLiteral("launchpadShare")).toString();
    return s;
}
}

QVariantMap SkinOverlay::toVariant() const
{
    return {{QStringLiteral("name"), name}, {QStringLiteral("base"), base}, {QStringLiteral("colors"), colors},
            {QStringLiteral("numbers"), numbers}};
}

QString SkinOverlay::artUrl(const QString &key) const
{
    const QString file = art.value(key).toString();
    if (file.isEmpty()) return {};
    const QString path = QDir::isAbsolutePath(file) ? file : QDir(dir).filePath(file);
    return QFileInfo::exists(path) ? QUrl::fromLocalFile(path).toString() : QString();
}

QList<SkinOverlay> SkinOverlays::installed()
{
    QList<SkinOverlay> out;
    QStringList seen;
    auto add = [&](const QString &skinDir) {
        SkinOverlay s = read(skinDir);
        if (!s.isValid() || seen.contains(s.name) || CodeSkins.contains(s.name)) return;
        seen << s.name;
        out << s;
    };
    if (const QString env = qEnvironmentVariable("SKEUOPEAR_SKIN"); !env.isEmpty()) add(env);
    const QStringList roots = QStandardPaths::locateAll(QStandardPaths::GenericDataLocation, QStringLiteral("skeuopear/skins"),
                                                        QStandardPaths::LocateDirectory);
    for (const QString &root : roots) {
        for (const QString &name : QDir(root).entryList(QDir::Dirs | QDir::NoDotAndDotDot, QDir::Name)) add(root + QLatin1Char('/') + name);
    }
    return out;
}

SkinOverlay SkinOverlays::find(const QString &name)
{
    for (const SkinOverlay &s : installed()) {
        if (s.name == name) return s;
    }
    return {};
}

QString SkinOverlays::choose(const QString &asked)
{
    QString name = asked;
    if (name.isEmpty()) name = KConfig(QStringLiteral("macdockrc")).group(QStringLiteral("General")).readEntry("skin", QString());
    if (!name.isEmpty()) return CodeSkins.contains(name) || find(name).isValid() ? name : CodeSkins.first();
    const QString lnf = KConfig(QStringLiteral("kdeglobals")).group(QStringLiteral("KDE")).readEntry("LookAndFeelPackage").toLower();
    if (!lnf.isEmpty()) {
        for (const SkinOverlay &s : installed()) {
            for (const QString &l : s.lookAndFeel) {
                if (!l.isEmpty() && lnf.contains(l.toLower())) return s.name;
            }
        }
    }
    // Pearluminium (and its old id, Pear Aluminium)
    if (lnf.contains(QLatin1String("pear")) && !lnf.contains(QLatin1String("skeuopear"))) return QStringLiteral("pearluminium");
    if (lnf.contains(QLatin1String("aluminium"))) return QStringLiteral("pearluminium");
    return CodeSkins.first();
}

QString SkinOverlays::baseOf(const QString &name)
{
    if (CodeSkins.contains(name)) return name;
    const SkinOverlay s = find(name);
    return s.isValid() ? s.base : CodeSkins.first();
}

QHash<QString, QString> SkinOverlays::renamedIds()
{
    QHash<QString, QString> out;
    for (const SkinOverlay &s : installed()) out.insert(s.renamedIds);
    return out;
}

QStringList SkinOverlays::renamed(const QStringList &ids)
{
    const QHash<QString, QString> map = renamedIds();
    QStringList out;
    for (const QString &id : ids) {
        const QString n = map.value(id, id);
        if (!out.contains(n)) out << n;
    }
    return out;
}
