// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// AgendaClient: QML view of the Assistente's read-only calendar on the session bus (org.assistente.Agenda1).
// Every call is asynchronous (a slow Drive never blocks plasmashell); the bus starts the service on the first call.
#pragma once
#include <QDBusServiceWatcher>
#include <QObject>
#include <QVariant>
#include <QtQml/qqmlregistration.h>

class AgendaClient : public QObject
{
    Q_OBJECT
    QML_ELEMENT
    // "unknown" before the first answer, "ok", "offline", "nodata", "loading" (from Status), "absent" (no Assistente)
    Q_PROPERTY(QString state READ state NOTIFY statusChanged)
    Q_PROPERTY(QVariantMap status READ status NOTIFY statusChanged)
    Q_PROPERTY(QVariantList rows READ rows NOTIFY rowsChanged)
    Q_PROPERTY(bool appInstalled READ appInstalled NOTIFY appInstalledChanged)
    Q_PROPERTY(QString appIcon READ appIcon NOTIFY appInstalledChanged)
public:
    explicit AgendaClient(QObject *parent = nullptr);

    QString state() const { return m_state; }
    QVariantMap status() const { return m_status; }
    QVariantList rows() const { return m_rows; }
    bool appInstalled() const;
    QString appIcon() const;

    // rows between two local "yyyy-MM-ddTHH:mm" times; kept and reloaded on Changed
    Q_INVOKABLE void load(const QString &start, const QString &end);
    Q_INVOKABLE void refresh();
    // opens the Assistente desk app (CAL2: at an item, through the bus)
    Q_INVOKABLE bool openApp();

Q_SIGNALS:
    void statusChanged();
    void rowsChanged();
    void appInstalledChanged();

private Q_SLOTS:
    void onChanged();

private:
    void callStatus();
    void callAgenda();
    QString m_state = QStringLiteral("unknown");
    QVariantMap m_status;
    QVariantList m_rows;
    QString m_start, m_end;
    quint64 m_agendaSerial = 0;
    QDBusServiceWatcher *m_watcher = nullptr;
};
