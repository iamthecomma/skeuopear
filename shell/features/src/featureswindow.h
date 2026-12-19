// Mac Features (FEAT1) — Skeuopear's own switches in one window, the approved layout C (pack R2-10 "formato"): a list of
// sections on the left, one page on the right, "Back to Defaults" under the list. Every value is read live from
// skeuopearrc (KConfig notify + a file watch, Principle 6) and written there with KConfig::Notify; the programs that use
// a key follow it themselves (frame plugin, Dock, keyremap daemon, skeuopear-motion.path's sync scripts, KWin scripts).
// FEAT2: the Status page's failure report, red dot and "Use the Previous Image…" live in imagestatus.h.
#pragma once

#include <KConfigWatcher>
#include <KSharedConfig>
#include <QDateTime>
#include <QAbstractButton>
#include <QList>
#include <QWidget>
#include <functional>

class QLabel;
class QListWidget;
class QStackedWidget;
class QSlider;
class QRadioButton;
class QFileSystemWatcher;
class QTimer;
class QVBoxLayout;
class ImageStatus;

// the Mac-style on/off switch (no stock Qt Widget has one): a pill track, a round knob; palette colours, so it follows
// the Skeuopear colour scheme; keyboard (Space) and click like a check box
class Switch : public QAbstractButton
{
    Q_OBJECT
public:
    explicit Switch(QWidget *parent = nullptr);
    QSize sizeHint() const override;

protected:
    void paintEvent(QPaintEvent *) override;
    bool hitButton(const QPoint &) const override { return true; }
};

// one switch in skeuopearrc: [group] key, the value used when no file has it, and what the row says
struct BoolSetting {
    QString group, key;
    bool fallback;
    QString title, text;
    Switch *control = nullptr;
    QWidget *row = nullptr;
};

class FeaturesWindow : public QWidget
{
    Q_OBJECT
public:
    explicit FeaturesWindow(QWidget *parent = nullptr);
    // section ids: status, keyboard, scrolling, trackpad, windows, dock, experiments
    bool showSection(const QString &id);
    QStringList sectionIds() const { return m_ids; }

private:
    QWidget *addPage(const QString &id, const QString &title, QVBoxLayout **body);
    QWidget *addSwitch(QVBoxLayout *body, const QString &group, const QString &key, bool fallback, const QString &title,
                       const QString &text);
    QWidget *addCorner(QVBoxLayout *body, const QString &key, const QString &title, const QString &text);
    void buildStatus();
    void buildKeyboard();
    void buildScrolling();
    void buildTrackpad();
    void buildWindows();
    void buildDock();
    void buildExperiments();
    void reload();        // skeuopearrc changed (us or anyone): every control shows the file again
    void write(const QString &group, const QString &key, const QVariant &value);
    void backToDefaults();
    void updateKeySample(bool mac);
    // SKEUOPEAR_FEATURES_DUMP=1 (nested tests): "features-pos NAME X Y" = window-local centre of every section row and of
    // every control on the shown page, so a test clicks the real widgets
    void dumpPositions();

    KSharedConfig::Ptr m_rc;
    QListWidget *m_list = nullptr;
    QStackedWidget *m_pages = nullptr;
    QStringList m_ids;
    QList<BoolSetting> m_bools;
    QList<std::function<void()>> m_reloaders;
    QList<QPair<QString, QString>> m_keys;      // every key Mac Features owns (Back to Defaults)
    QList<QLabel *> m_sampleKeys;
    QFileSystemWatcher *m_watch = nullptr;
    QTimer *m_reload = nullptr;
    bool m_loading = false;
    KConfigWatcher::Ptr m_watcherRef;
    QDateTime m_seen;
    // FEAT2: the Status page's body (failure report, "Use the previous image" go here); its list row is m_list->item(0)
    QVBoxLayout *m_statusBody = nullptr;
    ImageStatus *m_image = nullptr; // FEAT2, imagestatus.h
};
