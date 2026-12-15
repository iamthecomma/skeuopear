// macdock — a folder's newest files (the Downloads stack) or just whether it holds anything (the Trash), kept up to
// date by inotify through QFileSystemWatcher: nothing polls.
#pragma once

#include <QAbstractListModel>
#include <QDateTime>
#include <QFileSystemWatcher>
#include <QTimer>

class FolderWatch : public QAbstractListModel
{
    Q_OBJECT
    Q_PROPERTY(QString path READ path WRITE setPath NOTIFY pathChanged)
    Q_PROPERTY(QString url READ url NOTIFY pathChanged)
    Q_PROPERTY(QString title READ title NOTIFY pathChanged)
    Q_PROPERTY(int count READ count NOTIFY countChanged)
    Q_PROPERTY(int limit MEMBER m_limit NOTIFY limitChanged)
    Q_PROPERTY(int revision READ revision NOTIFY revisionChanged)
    Q_PROPERTY(QString displayAs READ displayAs NOTIFY stackDisplayChanged)
    // the Trash's drawing: perforated | mesh | ribbed (empty = the skin's own)
public:
    enum Roles { NameRole = Qt::UserRole + 1, PathRole, UrlRole, IconRole, IsImageRole, IsDirRole };

    explicit FolderWatch(QObject *parent = nullptr);

    QString path() const { return m_path; }
    void setPath(const QString &p);
    QString url() const;
    QString title() const;
    int count() const { return m_items.size(); }
    int revision() const { return m_revision; }
    QString displayAs() const;
    Q_INVOKABLE QVariantMap get(int row) const;

    int rowCount(const QModelIndex &parent = {}) const override;
    QVariant data(const QModelIndex &index, int role) const override;
    QHash<int, QByteArray> roleNames() const override;

    Q_INVOKABLE void open(int row);           // with its default app
    Q_INVOKABLE void openFolder();            // in the file manager
    Q_INVOKABLE void moveToTrash(const QVariantList &urls);
    Q_INVOKABLE void showTrashMenu(int x, int y);
    Q_INVOKABLE void showStackMenu(int x, int y);
    Q_INVOKABLE static QString standardPath(const QString &which); // "downloads", "trash"

Q_SIGNALS:
    void pathChanged();
    void countChanged();
    void limitChanged();
    void stackDisplayChanged();
    void revisionChanged();

private:
    struct Item {
        QString name, path, icon;
        bool image = false, dir = false;
        QDateTime added;
    };
    void rescan();
    QString m_path;
    QFileSystemWatcher m_watch;
    QTimer m_settle;
    QList<Item> m_items;
    int m_limit = 0; // 0: all
    int m_revision = 0;
};
