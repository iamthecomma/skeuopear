// macdock — Launchpad inside the Dock (MOD-REGISTRY §6, D3). The full-screen grid of every app used to be a Plasma
// widget in the Dock panel (launchpad/, Kicker's models); here it is part of the Dock program: its own app list
// (KDE's menu tree through KService), its own saved arrangement (macdockrc [Launchpad], imported once from the
// widget), and a full-screen layer-shell window made once at start, so opening it is instant.
#pragma once

#include <QObject>
#include <QPointer>
#include <QVariantList>
#include <QVariantMap>

class QQmlEngine;
class QQuickWindow;
class QMenu;
class DockModel;

class LaunchpadHost : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.fedoramountainlion.macdock.Launchpad")
    Q_PROPERTY(QVariantList apps READ apps NOTIFY appsChanged)
    Q_PROPERTY(QString layout READ layout WRITE setLayout NOTIFY layoutChanged)
    Q_PROPERTY(QStringList hiddenApps READ hiddenApps WRITE setHiddenApps NOTIFY hiddenAppsChanged)
    Q_PROPERTY(QString skin READ skin CONSTANT)
    Q_PROPERTY(bool menuOpen READ menuOpen NOTIFY menuOpenChanged)
public:
    LaunchpadHost(QQmlEngine *engine, DockModel *dock, const QString &skin, QObject *parent = nullptr);
    ~LaunchpadHost() override;

    // once: the Launchpad widget's arrangement + removed apps into macdockrc [Launchpad] (no-op when already there)
    static void importFromWidget();

    // builds the window (hidden); false when the QML failed to load
    bool load();

    QVariantList apps() const { return m_apps; }
    QString layout() const { return m_layout; }
    void setLayout(const QString &json);
    QStringList hiddenApps() const { return m_hidden; }
    void setHiddenApps(const QStringList &ids);
    QString skin() const { return m_skin; }
    bool menuOpen() const { return m_menu != nullptr; }
    // tools: $MACDOCK_LAUNCHPAD_TEST (a JSON file: wallpaper, layout, steps) parsed, or null
    Q_INVOKABLE QVariant testData() const;

    Q_INVOKABLE void launch(const QString &id);
    // [{text, icon, actionId}] for an app's right-click menu: its own actions (jump list) and Keep in Dock
    Q_INVOKABLE QVariantList actionsFor(const QString &id) const;
    Q_INVOKABLE void runAction(const QString &id, const QString &actionId);
    Q_INVOKABLE QString wallpaperUrl() const;
    // Mountain Lion's Apple art (close box, folder linen): never in this repo or binary. Looked up at run time in
    // ~/.local/share/macdock/art (install.sh copies it from the local skeuo-library), then in the skeuo-library
    // itself; "" when absent (and always for Pearluminium) → QML draws its own.
    Q_INVOKABLE QString art(const QString &name) const;
    // Pearluminium's table: the wood (the drawer's front) and the felt the user picked in Atelier › Materials › In Apps ›
    // Launchpad table, from ~/.config/macdock/skin.json {"table-wood": path, "table-felt": path}; read at every opening.
    // {wood, woodTiled, felt, feltTiled}: a material tile from Atelier (~/.local/share/atelier/materials/, made at 2x)
    // is tiled at half its size; any other picture is laid once, cropped; a missing part = our own art (tiles).
    Q_INVOKABLE QVariantMap tableSkin() const;
    Q_INVOKABLE void raiseDock();   // after Launchpad's first frame: the Dock mapped again, above it
    Q_INVOKABLE QVariantMap touchpadSettings() const;
    // items: [{text, icon, enabled, separator, checkable, checked}] → menuChosen(index) or menuClosed()
    Q_INVOKABLE void popupMenu(const QVariantList &items, qreal x, qreal y);
    // the window's keyboard: on while open (search field), off while closed
    Q_INVOKABLE void setShown(bool shown);

public Q_SLOTS:
    Q_SCRIPTABLE void toggle();      // the Dock's Launchpad place, the D-Bus call, the global shortcut

Q_SIGNALS:
    void appsChanged();
    void layoutChanged();
    void hiddenAppsChanged();
    void menuOpenChanged();
    void menuChosen(int index);
    void menuClosed();
    void toggleRequested();

private:
    void collect();

    QQmlEngine *m_engine;
    DockModel *m_dock;
    QString m_skin;
    QPointer<QQuickWindow> m_window;
    QPointer<QMenu> m_menu;
    QVariantList m_apps;
    QString m_layout;
    QStringList m_hidden;
};
