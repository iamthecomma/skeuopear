// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
#include "wheelpolicy.h"
#include <QSettings>
#include <QStandardPaths>

WheelPolicy::WheelPolicy(QObject *parent)
    : QObject(parent)
    , m_needsFocus(readNeedsFocus())
{
}

bool WheelPolicy::readNeedsFocus()
{
    // KConfig cascade: the first file (user's, then XDG_CONFIG_DIRS) that has the key wins
    const auto files = QStandardPaths::locateAll(QStandardPaths::GenericConfigLocation, QStringLiteral("skeuopearrc"));
    for (const QString &file : files) {
        QSettings s(file, QSettings::IniFormat);
        const QVariant v = s.value(QStringLiteral("Input/WheelNeedsFocus"));
        if (v.isValid())
            return v.toString().trimmed().compare(QStringLiteral("false"), Qt::CaseInsensitive) != 0;
    }
    return true;
}
