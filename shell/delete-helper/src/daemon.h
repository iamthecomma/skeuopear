// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <QElapsedTimer>
#include <QList>
#include <QObject>
#include <QPointer>
#include <QQueue>
#include <QStringList>
#include <QTimer>
#include <QUrl>
#include <QVariant>

#include <optional>

#include <KJob>

inline constexpr auto kService = "org.skeuopear.Delete";
inline constexpr auto kPath = "/Delete";
inline constexpr auto kInterface = "org.skeuopear.Delete";

// D-Bus object /Delete. Requests are queued and run one after another in this process.
class DeleteDaemon : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.skeuopear.Delete")

public:
    explicit DeleteDaemon(QObject *parent = nullptr);

public Q_SLOTS:
    Q_SCRIPTABLE uint Trash(const QStringList &urls);
    Q_SCRIPTABLE uint Delete(const QStringList &urls);
    // keys: active (bool), fraction (double 0..1), items (uint, URLs not yet done)
    Q_SCRIPTABLE QVariantMap Status() const;

Q_SIGNALS:
    Q_SCRIPTABLE void Progress(double fraction);
    Q_SCRIPTABLE void Finished(uint id, bool ok, const QString &error);

private:
    enum class Op { Trash, Delete };
    struct Request {
        uint id = 0;
        Op op = Op::Trash;
        QList<QUrl> urls;
    };

    uint enqueue(Op op, const QList<QUrl> &urls);
    void startNext();
    void onResult(KJob *job);
    void onTick();
    void onIdle();
    double overallFraction() const;
    void reportFailure(const Request &req, const QString &error);

    QQueue<Request> m_queue;
    std::optional<Request> m_current;
    QPointer<KJob> m_job;
    QElapsedTimer m_elapsed;
    QTimer m_tick; // progress throttle, ~5/s
    QTimer m_idle; // quit after idle
    uint m_nextId = 1;
    uint m_batchDone = 0; // requests finished since the queue was last empty
    uint m_batchTotal = 0;
    bool m_progressShown = false;
    double m_lastSent = -1.0;
    int m_openNotifications = 0; // keep running while "Try Again" can still be clicked
};

// --sound-watch: KDirNotify FilesAdded("trash:/...") plays the Trash sound at once (sound()), unless one played less
// than a quiet second ago; every signal restarts that second, so one operation (KIO signals per item and again at the end)
// = one sound.
class TrashSoundWatch : public QObject
{
    Q_OBJECT
public:
    explicit TrashSoundWatch(QTimer *debounce)
        : QObject(debounce)
        , m_debounce(debounce)
    {
    }
public Q_SLOTS:
    void filesAdded(const QString &dir)
    {
        if (!dir.startsWith(QLatin1String("trash:"))) {
            return;
        }
        if (!m_debounce->isActive()) {
            Q_EMIT sound();
        }
        m_debounce->start();
    }
Q_SIGNALS:
    void sound();

private:
    QTimer *m_debounce;
};

