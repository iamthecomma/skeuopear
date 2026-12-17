// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* R3W: WheelPolicy.needsFocus — skeuopearrc [Input] WheelNeedsFocus (default true): our Qt Quick controls (style
   Slider/SpinBox/ComboBox, Plasma components overlays) let the wheel pass to the view under them until clicked.
   Read once per process (user file first, then /etc/xdg), no KConfig dependency: this module is Qt-only. */
#pragma once
#include <QObject>
#include <QtQml/qqmlregistration.h>

class WheelPolicy : public QObject
{
    Q_OBJECT
    QML_ELEMENT
    QML_SINGLETON
    Q_PROPERTY(bool needsFocus READ needsFocus CONSTANT)
public:
    explicit WheelPolicy(QObject *parent = nullptr);
    bool needsFocus() const { return m_needsFocus; }
    static bool readNeedsFocus();

private:
    bool m_needsFocus;
};
