// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* R3W: the mouse wheel changes a value control only after it was clicked (user 2026-12-17; macOS/GNOME behaviour).
   Value controls = QAbstractSlider except QScrollBar (QSlider, QDial), QAbstractSpinBox, QComboBox.
   - focus policy WheelFocus -> StrongFocus, so the wheel never hands them the focus (Qt gives focus before delivery);
   - a wheel event over one that has no focus is ignored, so QApplication passes it to the parent: the scroll area
     under the control scrolls (our ScrollManager on its viewport sees it as any other wheel).
   skeuopearrc [Input] WheelNeedsFocus (default true, cascades from /etc/xdg); false = stock Qt behaviour, live.
   Everything is given back on unpolish (style change): old focus policy, no filter. */
#pragma once

#include <KConfigWatcher>
#include <QHash>
#include <QObject>

class QWidget;

namespace Skeuopear
{

class WheelFocusManager : public QObject
{
    Q_OBJECT
public:
    explicit WheelFocusManager(QObject *parent = nullptr);
    ~WheelFocusManager() override;
    void registerWidget(QWidget *widget);
    void unregisterWidget(QWidget *widget);
    bool eventFilter(QObject *object, QEvent *event) override;
    static bool isValueControl(const QWidget *widget);

private:
    struct Entry {
        Qt::FocusPolicy before; // the widget's own policy when we met it
        bool changed; // we set StrongFocus (only then do we put `before` back)
    };
    void readConfig();
    void apply(QWidget *widget, Entry &entry);
    void restore(QWidget *widget, Entry &entry);

    bool m_on = true;
    KConfigWatcher::Ptr m_watcher;
    QHash<QWidget *, Entry> m_widgets;
};

} // namespace Skeuopear
