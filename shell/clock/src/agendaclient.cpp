// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
#include "agendaclient.h"

#include <KIO/ApplicationLauncherJob>
#include <KService>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCallWatcher>
#include <QDBusPendingReply>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>

namespace
{
const QString kService = QStringLiteral("org.assistente.Agenda");
const QString kPath = QStringLiteral("/org/assistente/Agenda");
const QString kIface = QStringLiteral("org.assistente.Agenda1");
const QString kDeskApp = QStringLiteral("app.assistente.claude.desk");
}

AgendaClient::AgendaClient(QObject *parent)
    : QObject(parent)
{
    auto bus = QDBusConnection::sessionBus();
    bus.connect(kService, kPath, kIface, QStringLiteral("Changed"), this, SLOT(onChanged()));
    m_watcher = new QDBusServiceWatcher(kService, bus, QDBusServiceWatcher::WatchForOwnerChange, this);
    connect(m_watcher, &QDBusServiceWatcher::serviceOwnerChanged, this, [this](const QString &, const QString &, const QString &owner) {
        if (!owner.isEmpty())
            onChanged();
    });
}

bool AgendaClient::appInstalled() const
{
    return bool(KService::serviceByDesktopName(kDeskApp));
}

QString AgendaClient::appIcon() const
{
    const auto s = KService::serviceByDesktopName(kDeskApp);
    return s ? s->icon() : QString();
}

void AgendaClient::load(const QString &start, const QString &end)
{
    m_start = start;
    m_end = end;
    callAgenda();
}

void AgendaClient::refresh()
{
    callStatus();
    if (!m_start.isEmpty())
        callAgenda();
    Q_EMIT appInstalledChanged(); // the user may have installed the app since
}

void AgendaClient::onChanged()
{
    refresh();
}

void AgendaClient::callStatus()
{
    auto msg = QDBusMessage::createMethodCall(kService, kPath, kIface, QStringLiteral("Status"));
    auto *w = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(msg, 30000), this);
    connect(w, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        QDBusPendingReply<QString> r = *w;
        if (r.isError()) {
            m_status = {{QStringLiteral("state"), QStringLiteral("absent")}, {QStringLiteral("problem"), r.error().message()}};
            m_state = QStringLiteral("absent");
        } else {
            m_status = QJsonDocument::fromJson(r.value().toUtf8()).object().toVariantMap();
            m_state = m_status.value(QStringLiteral("state")).toString();
        }
        Q_EMIT statusChanged();
    });
}

void AgendaClient::callAgenda()
{
    const quint64 serial = ++m_agendaSerial;
    auto msg = QDBusMessage::createMethodCall(kService, kPath, kIface, QStringLiteral("Agenda"));
    msg << m_start << m_end;
    auto *w = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(msg, 30000), this);
    connect(w, &QDBusPendingCallWatcher::finished, this, [this, serial](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        if (serial != m_agendaSerial)
            return; // an older range: the popup moved on
        QDBusPendingReply<QString> r = *w;
        m_rows = r.isError() ? QVariantList() : QJsonDocument::fromJson(r.value().toUtf8()).array().toVariantList();
        Q_EMIT rowsChanged();
    });
}

bool AgendaClient::openApp()
{
    const auto s = KService::serviceByDesktopName(kDeskApp);
    if (!s)
        return false;
    auto *job = new KIO::ApplicationLauncherJob(s);
    job->start();
    return true;
}
