// Mac Features › Status (FEAT2, pack R2-10 sozinho.1/.2/.6): the image's state on the Status page.
//  - failure report: ci-watch (user timer) writes ${XDG_STATE_HOME:-~/.local/state}/skeuopear/ci-status
//    (status=passing|failing|unknown, checked=, url=); "failing" = the newest image could not be built. Only then: a red
//    dot on the Status row and on the window icon, and a notice on the page (watched live).
//  - "Use the Previous Image…": `rpm-ostree rollback` (Fedora's own polkit rule lets a local wheel user roll back with
//    no password); the restart stays his click (KDE's own restart prompt). Which image it goes to is read from
//    `rpm-ostree status --json` first and said on the page.
// Tests: SKEUOPEAR_RPMOSTREE=<stub> replaces the rpm-ostree program (status --json / rollback), so nothing real rolls back;
// SKEUOPEAR_FEATURES_TEST_ROLLBACK=1 presses the button once the window shows, without the question (offscreen CI).
#pragma once

#include <QObject>
#include <QString>

class QFileSystemWatcher;
class QLabel;
class QListWidgetItem;
class QPushButton;
class QVBoxLayout;
class QWidget;

class ImageStatus : public QObject
{
    Q_OBJECT
public:
    // body = the Status page's layout (adds its widgets there), row = the Status row of the section list
    ImageStatus(QVBoxLayout *body, QListWidgetItem *row, QWidget *window);
    bool failing() const { return m_failing; }
    void usePrevious(bool ask);

    static QString statusFile();
    static constexpr int DotRole = Qt::UserRole + 41; // list rows: bool, draw a red dot at the right

private:
    void readFailure();
    void readDeployments();
    void restart();
    QString program() const;

    QListWidgetItem *m_row;
    QWidget *m_window;
    QLabel *m_title = nullptr, *m_revision = nullptr, *m_failText = nullptr, *m_prevText = nullptr;
    QWidget *m_failBox = nullptr;
    QPushButton *m_prev = nullptr, *m_restart = nullptr;
    QFileSystemWatcher *m_watch = nullptr;
    QString m_url, m_target;
    bool m_failing = false, m_done = false;
};
