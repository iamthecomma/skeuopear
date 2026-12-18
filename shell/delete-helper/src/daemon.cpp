// SPDX-License-Identifier: GPL-3.0-or-later
#include "daemon.h"

#include <KDirNotify>
#include <KIO/CopyJob>
#include <KIO/DeleteJob>
#include <KIO/Global>
#include <KIO/OpenFileManagerWindowJob>
#include <KLocalizedString>
#include <KNotification>

#include <QCoreApplication>
#include <QFileInfo>
#include <QSet>

#include <algorithm>
#include <cstdio>
#include <utility>

namespace
{
QList<QUrl> toUrls(const QStringList &strings)
{
    QList<QUrl> urls;
    for (const QString &s : strings) {
        QUrl u(s);
        if (u.scheme().isEmpty() && s.startsWith(QLatin1Char('/'))) {
            u = QUrl::fromLocalFile(s);
        }
        if (u.isValid() && !u.isRelative()) {
            urls.append(u);
        }
    }
    return urls;
}

bool stillThere(const QUrl &u)
{
    if (!u.isLocalFile()) {
        return true; // cannot tell cheaply; assume it is
    }
    const QFileInfo fi(u.toLocalFile());
    return fi.exists() || fi.isSymLink();
}

int idleMs()
{
    bool ok = false;
    const int ms = qEnvironmentVariableIntValue("SKEUOPEAR_DELETE_IDLE_MS", &ok);
    return ok && ms > 0 ? ms : 60 * 1000;
}
} // namespace

DeleteDaemon::DeleteDaemon(QObject *parent)
    : QObject(parent)
{
    m_tick.setInterval(200);
    connect(&m_tick, &QTimer::timeout, this, &DeleteDaemon::onTick);
    m_idle.setSingleShot(true);
    m_idle.setInterval(idleMs());
    connect(&m_idle, &QTimer::timeout, this, &DeleteDaemon::onIdle);
    m_idle.start();
}

uint DeleteDaemon::Trash(const QStringList &urls)
{
    return enqueue(Op::Trash, toUrls(urls));
}

uint DeleteDaemon::Delete(const QStringList &urls)
{
    return enqueue(Op::Delete, toUrls(urls));
}

QVariantMap DeleteDaemon::Status() const
{
    const bool active = m_job || !m_queue.isEmpty();
    uint items = m_current ? uint(m_current->urls.size()) : 0;
    for (const Request &r : m_queue) {
        items += uint(r.urls.size());
    }
    return {
        {QStringLiteral("active"), active},
        {QStringLiteral("fraction"), active ? overallFraction() : 0.0},
        {QStringLiteral("items"), items},
    };
}

uint DeleteDaemon::enqueue(Op op, const QList<QUrl> &urls)
{
    if (urls.isEmpty()) {
        return 0;
    }
    // Items leave every view at once; the real work follows.
    org::kde::KDirNotify::emitFilesRemoved(urls);

    const Request req{m_nextId++, op, urls};
    m_queue.enqueue(req);
    ++m_batchTotal;
    m_idle.stop();
    if (!m_job) {
        // Let the D-Bus reply go out before the job starts.
        QTimer::singleShot(0, this, &DeleteDaemon::startNext);
    }
    return req.id;
}

void DeleteDaemon::startNext()
{
    if (m_job) {
        return;
    }
    if (m_queue.isEmpty()) {
        if (m_progressShown) {
            Q_EMIT Progress(1.0);
        }
        m_batchDone = m_batchTotal = 0;
        m_progressShown = false;
        m_lastSent = -1.0;
        m_idle.start();
        return;
    }
    m_current = m_queue.dequeue();
    KJob *job = m_current->op == Op::Trash ? static_cast<KJob *>(KIO::trash(m_current->urls, KIO::HideProgressInfo))
                                           : static_cast<KJob *>(KIO::del(m_current->urls, KIO::HideProgressInfo));
    m_job = job;
    connect(job, &KJob::result, this, &DeleteDaemon::onResult);
    m_elapsed.start(); // KIO jobs start by themselves
    m_tick.start();
}

double DeleteDaemon::overallFraction() const
{
    double cur = 0.0;
    if (m_job) {
        auto part = [this](KJob::Unit unit) {
            const qulonglong total = m_job->totalAmount(unit);
            return total ? double(m_job->processedAmount(unit)) / double(total) : 0.0;
        };
        // A trash on the same filesystem is a rename: bytes never move, files do.
        cur = std::max({part(KJob::Bytes), part(KJob::Files), m_job->percent() / 100.0});
    }
    if (m_batchTotal == 0) {
        return 0.0;
    }
    return std::clamp((m_batchDone + cur) / double(m_batchTotal), 0.0, 1.0);
}

void DeleteDaemon::onTick()
{
    if (!m_job || m_elapsed.elapsed() < 2000) {
        return;
    }
    const double f = overallFraction();
    if (f - m_lastSent >= 0.001) {
        m_lastSent = f;
        m_progressShown = true;
        Q_EMIT Progress(f);
    }
}

void DeleteDaemon::onResult(KJob *job)
{
    m_tick.stop();
    const Request req = *m_current;
    m_current.reset();
    m_job = nullptr; // KJob deletes itself (autoDelete)
    ++m_batchDone;

    const bool ok = job->error() == 0;
    const QString error = ok ? QString() : job->errorString();
    const char *verb = req.op == Op::Trash ? "trash" : "delete";
    if (ok) {
        std::fprintf(stderr, "skeuopear-delete: #%u %s ok, %lld items, %.1f s\n", req.id, verb, qlonglong(req.urls.size()), m_elapsed.elapsed() / 1000.0);
        // Quiet success = only the sound. A trash plays it through the watcher (KDirNotify trash:/, every app); a
        // permanent delete adds nothing to the Trash, so the daemon plays it itself.
        if (req.op == Op::Delete) {
            KNotification::event(QStringLiteral("deleted"), QString(), QString(), QString(), KNotification::CloseOnTimeout,
                                 QStringLiteral("skeuopear-delete"));
        }
    } else {
        std::fprintf(stderr, "skeuopear-delete: #%u %s FAILED: %s\n", req.id, verb, qPrintable(error));
        reportFailure(req, error);
    }
    Q_EMIT Finished(req.id, ok, error);
    startNext();
}

void DeleteDaemon::reportFailure(const Request &req, const QString &error)
{
    // Whatever is left must show up again in every view.
    QList<QUrl> left;
    QSet<QUrl> parents;
    for (const QUrl &u : req.urls) {
        if (stillThere(u)) {
            left.append(u);
        }
        parents.insert(KIO::upUrl(u));
    }
    for (const QUrl &dir : std::as_const(parents)) {
        org::kde::KDirNotify::emitFilesAdded(dir);
    }
    if (left.isEmpty()) {
        left = req.urls;
    }
    const int n = int(left.size());

    auto *note = new KNotification(QStringLiteral("deleteFailed"), KNotification::Persistent);
    note->setComponentName(QStringLiteral("skeuopear-delete"));
    note->setIconName(QStringLiteral("dialog-error"));
    note->setTitle(req.op == Op::Trash ? i18np("Couldn't move %1 item to the Trash", "Couldn't move %1 items to the Trash", n)
                                       : i18np("Couldn't delete %1 item", "Couldn't delete %1 items", n));
    note->setText(error);
    const Op op = req.op;
    connect(note->addAction(i18n("Try Again")), &KNotificationAction::activated, this, [this, op, left] {
        enqueue(op, left);
    });
    connect(note->addAction(i18n("Show")), &KNotificationAction::activated, this, [left] {
        KIO::highlightInFileManager(left);
    });
    ++m_openNotifications;
    connect(note, &KNotification::closed, this, [this] {
        --m_openNotifications;
        if (!m_job && m_queue.isEmpty()) {
            m_idle.start();
        }
    });
    note->sendEvent();
}

void DeleteDaemon::onIdle()
{
    if (m_job || !m_queue.isEmpty() || m_openNotifications > 0) {
        return;
    }
    std::fprintf(stderr, "skeuopear-delete: idle, quitting\n");
    QCoreApplication::quit();
}
