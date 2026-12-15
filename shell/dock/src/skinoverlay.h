// macdock — skins added from outside this repository (skins/README.md: a skin is data, never code).
//
// The Dock draws two skins in code: "skeuopear" (smoked glass, the default) and "pearluminium" (graphite). Any other
// skin is a folder with a `dock/dock.json`, found in $SKEUOPEAR_SKIN or in <data dir>/skeuopear/skins/<name>/:
//
//   { "name": "…", "base": "skeuopear"|"pearluminium",
//     "lookAndFeel": ["…"],              // global theme ids (substrings) that pick this skin
//     "colors": { "slabTop": "#rrggbb" or "#aarrggbb", … },   // any colour key of qml/Skin.qml
//     "numbers": { "radius": 8 },
//     "art": { "closeBox": "file", "folderBand": "file" },   // Launchpad pictures; relative to dock/ or absolute
//     "renamedIds": { "old.app.id": "new.app.id" },          // ids this skin's older installs used (macdockrc)
//     "launchpadShare": "path under ~/.config" }             // where Launchpad tells the app menu what it holds
//
// Such a skin may point at pictures that cannot be shared: they stay on the machine that has them. Nothing of a skin
// folder is built into the program.
#pragma once

#include <QHash>
#include <QString>
#include <QStringList>
#include <QVariantMap>

struct SkinOverlay {
    QString name;          // folder name (or dock.json "name")
    QString base;          // the code-drawn skin it starts from
    QString dir;           // the folder holding dock.json
    QStringList lookAndFeel;
    QVariantMap colors;
    QVariantMap numbers;
    QVariantMap art;
    QHash<QString, QString> renamedIds;
    QString launchpadShare;
    bool isValid() const { return !name.isEmpty(); }
    // for QML: {name, base, colors, numbers}
    QVariantMap toVariant() const;
    // a file URL for one of its pictures, "" when it has none or the file is missing
    QString artUrl(const QString &key) const;
};

namespace SkinOverlays {
// every installed skin folder, $SKEUOPEAR_SKIN first
QList<SkinOverlay> installed();
SkinOverlay find(const QString &name);
// the skin to use: --skin, else macdockrc [General] skin, else a skin folder whose lookAndFeel matches the global theme,
// else "pearluminium" for a Pear/Aluminium global theme, else "skeuopear"
QString choose(const QString &asked);
// the code-drawn skin a name stands on
QString baseOf(const QString &name);
// old id → new id, from every installed skin folder (an older install's places keep working after a rename)
QHash<QString, QString> renamedIds();
// ids → ids with renamedIds applied (order kept, duplicates dropped)
QStringList renamed(const QStringList &ids);
}
