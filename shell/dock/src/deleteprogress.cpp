// SPDX-License-Identifier: GPL-3.0-or-later
#include "deleteprogress.h"

#include <QDBusConnection>
#include <QDBusInterface>
#include <QDBusReply>
#include <QTimer>
#include <QVariantMap>

static const char *kService = "org.skeuopear.Delete";
static const char *kPath = "/Delete";
static const char *kIface = "org.skeuopear.Delete";

DeleteProgress::DeleteProgress(QObject *parent)
    : QObject(parent)
{
    auto bus = QDBusConnection::sessionBus();
    bus.connect(QString(), QLatin1String(kPath), QLatin1String(kIface), QStringLiteral("Progress"), this, SLOT(onProgress(double)));
    bus.connect(QString(), QLatin1String(kPath), QLatin1String(kIface), QStringLiteral("Finished"), this,
                SLOT(onFinished(uint, bool, QString)));
    // test hook for pictures: SKEUOPEAR_FAKE_DELETE=0.62 shows the ring at that fraction
    bool ok = false;
    const double fake = qEnvironmentVariable("SKEUOPEAR_FAKE_DELETE").toDouble(&ok);
    if (ok) { m_active = true; m_fraction = fake; }
}

bool DeleteProgress::trash(const QStringList &urls)
{
    QDBusInterface helper{QLatin1String(kService), QLatin1String(kPath), QLatin1String(kIface)};
    if (!helper.isValid()) return false;   // not installed / cannot be activated
    QDBusReply<uint> r = helper.call(QStringLiteral("Trash"), urls);
    return r.isValid();
}

void DeleteProgress::onProgress(double fraction)
{
    m_active = fraction < 1.0;
    m_fraction = qBound(0.0, fraction, 1.0);
    Q_EMIT changed();
}

void DeleteProgress::onFinished(uint, bool, const QString &)
{
    // the queue may hold more: ask the helper where it stands
    QTimer::singleShot(0, this, &DeleteProgress::poll);
}

void DeleteProgress::poll()
{
    QDBusInterface helper{QLatin1String(kService), QLatin1String(kPath), QLatin1String(kIface)};
    QDBusReply<QVariantMap> r = helper.call(QStringLiteral("Status"));
    const bool active = r.isValid() && r.value().value(QStringLiteral("active")).toBool();
    if (!active) { m_active = false; m_fraction = 0; Q_EMIT changed(); }
}
