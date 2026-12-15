// SPDX-License-Identifier: GPL-3.0-or-later
// Desktop icons: one transparent full-screen layer-shell surface (LayerBottom, all four anchors, exclusive zone -1).
// Icons sit in columns from the top RIGHT like the Mac; moved icons are saved in ~/.config/skeuopear-desktoprc.
#pragma once

#include <KConfig>
#include <KFileItem>
#include <QHash>
#include <QPixmap>
#include <QSet>
#include <QUrl>
#include <QWidget>

class KCoreDirLister;
class QuickLookPanel;

class DesktopIcons : public QWidget
{
    Q_OBJECT
public:
    struct Options {
        QUrl dir;
        int topMargin = 30;  // menu bar
        int rightMargin = 0;
        bool layerShell = true;
    };
    DesktopIcons(const Options &opt, QuickLookPanel *quickLook);
    ~DesktopIcons() override;

    bool selectByName(const QString &name); // also makes it the current icon
    void selectFirst();                     // the top-right icon
    KFileItem currentItem() const;
    void toggleQuickLook(bool animate = true);

Q_SIGNALS:
    void loaded();

protected:
    void paintEvent(QPaintEvent *) override;
    void resizeEvent(QResizeEvent *) override;
    void mousePressEvent(QMouseEvent *) override;
    void mouseMoveEvent(QMouseEvent *) override;
    void mouseReleaseEvent(QMouseEvent *) override;
    void mouseDoubleClickEvent(QMouseEvent *) override;
    void keyPressEvent(QKeyEvent *) override;

private:
    struct Icon {
        KFileItem item;
        QPoint cell;  // x = column counted from the right, y = row from the top
        QPixmap thumb; // KIO preview, null = use the mimetype icon
    };
    void addItems(const KFileItemList &items);
    void removeItems(const KFileItemList &items);
    void refreshItems(const QList<QPair<KFileItem, KFileItem>> &pairs);
    void requestThumbs(const KFileItemList &items);
    void relayout();
    void moveCurrent(int key);
    void open(const KFileItem &item);
    void savePosition(const QString &name, QPoint cell);
    int indexOf(const QString &name) const;
    int iconAt(QPoint pos) const;
    int rows() const;
    int cols() const;
    QRect cellRect(QPoint cell) const;
    QRect iconRect(QPoint cell) const;
    QRect hitRect(QPoint cell) const;
    QPoint cellAt(QPoint pos) const;
    void paintIcon(QPainter &p, const Icon &icon, QPoint offset, bool selected);

    Options m_opt;
    QuickLookPanel *m_quickLook;
    KCoreDirLister *m_lister;
    KConfig m_config;
    QList<Icon> m_icons;
    QHash<QString, QPoint> m_saved; // [Positions] name=col,row
    QSet<QString> m_selected;
    QString m_current;
    // mouse state
    int m_pressIndex = -1;
    QPoint m_pressPos;
    QPoint m_dragDelta;
    bool m_dragging = false;
    bool m_banding = false;
    QRect m_band;
};
