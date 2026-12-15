// SPDX-License-Identifier: GPL-3.0-or-later
// Quick Look panel: a dark rounded layer-shell surface (LayerOverlay, no anchors = centred) with NO title bar and NO
// buttons. Space or Escape closes it; arrow keys are handed back to the icons window (or cycle a D-Bus list).
#pragma once

#include <KFileItem>
#include <QImage>
#include <QPixmap>
#include <QPointer>
#include <QStringList>
#include <QVariantAnimation>
#include <QWidget>

namespace KIO { class PreviewJob; }
namespace LayerShellQt { class Window; }

class QuickLookPanel : public QWidget
{
    Q_OBJECT
public:
    explicit QuickLookPanel(bool layerShell);
    void showItem(const KFileItem &item, bool animate = true); // opens the panel when hidden, else swaps content
    void showExternal(const KFileItemList &items);              // D-Bus Preview(): arrows cycle this list
    void closePanel(bool animate = true);
    bool isOpen() const { return isVisible() && !m_closing; }

Q_SIGNALS:
    void navigate(int key); // arrow key while the panel holds the keyboard
    void closed();

protected:
    void paintEvent(QPaintEvent *) override;
    void keyPressEvent(QKeyEvent *) override;

private:
    enum Mode { Image, Text, Info };
    void load();
    void applySize(const QSize &s);
    QSize maxArea() const;

    LayerShellQt::Window *m_layer = nullptr;
    KFileItem m_item;
    KFileItemList m_external;
    int m_externalIndex = 0;
    Mode m_mode = Info;
    QImage m_image;
    QStringList m_lines;
    QPixmap m_thumb;
    QPointer<KIO::PreviewJob> m_job;
    QVariantAnimation m_anim;
    qreal m_t = 0;          // 0 = hidden, 1 = fully shown (drives fade + scale 0.9 -> 1)
    bool m_closing = false;
};

// org.skeuopear.Desktop /Desktop — lets the Dock / Dolphin reuse the panel.
class DesktopDBus : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.skeuopear.Desktop")
public:
    explicit DesktopDBus(QuickLookPanel *panel) : QObject(panel), m_panel(panel) {}
public Q_SLOTS:
    Q_SCRIPTABLE void Preview(const QStringList &urls);
private:
    QuickLookPanel *m_panel;
};
