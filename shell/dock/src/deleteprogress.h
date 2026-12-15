// SPDX-License-Identifier: GPL-3.0-or-later
// Skeuopear Dock — the background delete helper (shell/delete-helper, D-Bus org.skeuopear.Delete) seen from the Dock:
// its overall progress for the ring around the Trash (pack D3 "lixo" a), and drops on the Trash handed to it so a
// long delete never blocks anything. Falls back to the Dock's own KIO trash when the helper is not there.
#pragma once

#include <QObject>
#include <QStringList>

class DeleteProgress : public QObject
{
    Q_OBJECT
    Q_PROPERTY(bool active READ active NOTIFY changed)
    Q_PROPERTY(double fraction READ fraction NOTIFY changed)
public:
    explicit DeleteProgress(QObject *parent = nullptr);
    bool active() const { return m_active; }
    double fraction() const { return m_fraction; }
    // true = the helper took the files; false = not running/refused (the caller trashes them itself)
    Q_INVOKABLE bool trash(const QStringList &urls);

Q_SIGNALS:
    void changed();

private Q_SLOTS:
    void onProgress(double fraction);
    void onFinished(uint id, bool ok, const QString &error);

private:
    void poll();
    bool m_active = false;
    double m_fraction = 0;
};
