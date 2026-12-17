// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// R3W: org.kde.desktop's ComboBox, except that the wheel changes it only after it was clicked (activeFocus); before that the
// wheel goes on to the view under it. skeuopearrc [Input] WheelNeedsFocus=false gives the stock control back.
import QtQuick
import org.kde.desktop as Desktop
import org.kde.skeuopear.scroll as Sk

Desktop.ComboBox {
    id: control
    wheelEnabled: control.activeFocus || !Sk.WheelPolicy.needsFocus
    // WheelFocus would hand it the focus on the first wheel step (QQuickControl::wheelEvent)
    Binding on focusPolicy {
        when: Sk.WheelPolicy.needsFocus
        value: Qt.StrongFocus
    }
}
