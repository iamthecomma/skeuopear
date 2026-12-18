// macdock — the Dock's own window: a layer-shell surface on the screen's left edge (never a panel), always one
// size (so nothing ever resizes or jumps, at login or when apps come and go), taking clicks only where something
// is drawn, and reserving the Dock's thickness so maximised windows stop beside it and desktop icons stay out of it.
#pragma once

#include <QPoint>
#include <QQuickView>
#include <QRegion>
#include <QVariantList>

struct wl_surface;
class QMenu;

class DockWindow : public QQuickView
{
    Q_OBJECT
    Q_PROPERTY(int topInset READ topInset NOTIFY topInsetChanged)
    Q_PROPERTY(int thickness READ thickness CONSTANT)
    Q_PROPERTY(QString edge READ edge NOTIFY edgeChanged)
public:
    // edge: "left" (the user's own Dock, default), "right" or "bottom" (pack D3, 2026-12-15: every edge must work).
    // width = the window's extent away from the edge (room for labels and the stack popup beside the slab)
    explicit DockWindow(int thickness, int width, const QString &edge = QStringLiteral("left"));
    QString edge() const { return m_edge; }
    // live move between the two side edges (FEAT1: skeuopearrc [Dock] Position, the Dock menu, Mac Features);
    // "bottom" is only for the --edge test option (user 2026-12-18: never bottom), so it never switches live
    void setEdge(const QString &edge);
    // the user's choice: skeuopearrc [Dock] Position (left|right), else the old macdockrc [General] edge, else left
    static QString configuredEdge();
    static void writeConfiguredEdge(const QString &edge);
    // the part of the window under the menu bar: none when KWin already placed the window below it (it does: the
    // menu bar panel's reserved strip counts for layer surfaces too), the menu bar's height when it did not
    int topInset() const;
    int thickness() const { return m_thickness; }

    // rectangles (x, y, w, h) where the Dock takes clicks; everything else goes to the windows below
    Q_INVOKABLE void setInputRects(const QVariantList &rects);
    // keyboard focus only while the Downloads stack is open (Escape; a click elsewhere takes focus away → it closes)
    Q_INVOKABLE void setFocusable(bool on);
    // the window's extent away from the edge, as much as what is drawn there needs (DOCK3 2026-12-18): Qt Quick
    // redraws and KWin blends the WHOLE surface every frame, so a 609 px wide window cost ~4x the GPU of the slab
    // alone; clamped to [thickness, the width given at start]. Same look: nothing is drawn past what it reserves.
    Q_INVOKABLE void setAcross(int across);

    // tell plasmashell's desktop (its icons) to keep out of the Dock's strip; again on edge/screen/plasmashell changes
    void reserveDesktop();

    ::wl_surface *surface();
    static DockWindow *instance() { return s_instance; }
    void popupMenu(QMenu *menu, const QPoint &pos);

Q_SIGNALS:
    void topInsetChanged();
    void edgeChanged();

private:
    static int readMenuBarHeight();
    void applyAnchors();
    int m_thickness;
    int m_maxAcross;
    int m_across;
    QString m_edge;
    int m_menuBar;
    QRegion m_input;
    static inline DockWindow *s_instance = nullptr;
};
