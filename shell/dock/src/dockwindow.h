// macdock — the Dock's own window: a layer-shell surface on the screen's left edge (never a panel), always one
// size (so nothing ever resizes or jumps, at login or when apps come and go), taking clicks only where something
// is drawn, and reserving the Dock's thickness so maximised windows stop beside it.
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
public:
    explicit DockWindow(int thickness, int width);

    // the part of the window under the menu bar: none when KWin already placed the window below it (it does: the
    // menu bar panel's reserved strip counts for layer surfaces too), the menu bar's height when it did not
    int topInset() const;
    int thickness() const { return m_thickness; }

    // rectangles (x, y, w, h) where the Dock takes clicks; everything else goes to the windows below
    Q_INVOKABLE void setInputRects(const QVariantList &rects);
    // keyboard focus only while the Downloads stack is open (Escape; a click elsewhere takes focus away → it closes)
    Q_INVOKABLE void setFocusable(bool on);

    ::wl_surface *surface();
    static DockWindow *instance() { return s_instance; }
    void popupMenu(QMenu *menu, const QPoint &pos);

Q_SIGNALS:
    void topInsetChanged();

private:
    static int readMenuBarHeight();
    int m_thickness;
    int m_menuBar;
    QRegion m_input;
    static inline DockWindow *s_instance = nullptr;
};
