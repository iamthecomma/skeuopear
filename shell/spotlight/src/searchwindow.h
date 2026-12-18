// SPDX-License-Identifier: GPL-3.0-or-later
// skeuopear-search: centred Spotlight window (results list + preview) on KF6 KRunner.
#pragma once

#include <KRunner/QueryMatch>
#include <QHash>
#include <QIcon>
#include <QPixmap>
#include <QPointer>
#include <QWidget>

class QLineEdit;
class QTimer;
class QVariantAnimation;
namespace KRunner { class RunnerManager; }
namespace KIO { class PreviewJob; }

// One painted line of the list: a grey category header or a match row.
struct ResultRow {
    bool header = false;
    QString text;      // header label, or match title
    int match = -1;    // index into SearchWindow::m_matches
};

class ResultsView : public QWidget
{
    Q_OBJECT
public:
    explicit ResultsView(QWidget *parent);
    void setRows(const QList<ResultRow> &rows, const QList<KRunner::QueryMatch> *matches);
    void step(int delta);           // Up/Down, skips headers
    int currentMatch() const;       // index into matches, -1 if none
Q_SIGNALS:
    void currentChanged();
    void activated();
protected:
    void paintEvent(QPaintEvent *) override;
    void mousePressEvent(QMouseEvent *) override;
    void mouseDoubleClickEvent(QMouseEvent *) override;
    void wheelEvent(QWheelEvent *) override;
private:
    int rowY(int i) const;
    int rowAt(int y) const;
    void select(int row);
    QList<ResultRow> m_rows;
    const QList<KRunner::QueryMatch> *m_matches = nullptr;
    int m_current = -1;
    int m_scroll = 0;
};

class PreviewPane : public QWidget
{
    Q_OBJECT
public:
    explicit PreviewPane(QWidget *parent);
    void showMatch(const KRunner::QueryMatch *match);   // nullptr clears
protected:
    void paintEvent(QPaintEvent *) override;
private:
    QIcon m_icon;
    QPixmap m_thumb;
    QString m_title, m_subtitle;
    QList<std::pair<QString, QString>> m_facts;   // Kind / Size / Modified / Where for files
    QUrl m_url;
    QPointer<KIO::PreviewJob> m_job;
    QHash<QUrl, QPixmap> m_cache;
};

class SearchWindow : public QWidget
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.skeuopear.Search")
public:
    explicit SearchWindow(bool layerShell);
    void setShotMode(bool on) { m_shotMode = on; }
    static constexpr int Margin = 24;   // room for the soft shadow inside the surface
    static constexpr QSize PanelSize{720, 460};
    static constexpr int FieldHeight = 60;   // the closed panel: just the search field (Mac: results grow in below it)
public Q_SLOTS:
    Q_SCRIPTABLE void Toggle();
    Q_SCRIPTABLE void Query(const QString &text);
    void popup();
    void dismiss();
Q_SIGNALS:
    void settled();                 // no new matches for ~1.5 s after a query
protected:
    void paintEvent(QPaintEvent *) override;
    bool eventFilter(QObject *watched, QEvent *event) override;
    bool event(QEvent *event) override;
private:
    void onMatches(const QList<KRunner::QueryMatch> &matches);
    void runCurrent();
    void syncPreview();
    QRect panelRect() const;       // the full (open) panel inside the shadow margin
    QRect visiblePanel() const;    // the part shown now: field row + as much of the results as has grown in
    void setOpenHeight(int h);
    void growTo(bool open, bool animate);
    bool reduceMotion() const;

    bool m_layerShell;
    bool m_shotMode = false;
    KRunner::RunnerManager *m_manager;
    QLineEdit *m_field;
    ResultsView *m_results;
    PreviewPane *m_preview;
    QWidget *m_body;               // holds list + preview at full size; its height clips them (reveal, never stretch)
    QVariantAnimation *m_grow;
    int m_open = FieldHeight;      // visible panel height, FieldHeight .. PanelSize.height()
    QTimer *m_settle;
    QList<KRunner::QueryMatch> m_matches;
};
