// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Top-bar clock ("Fri 10:42 AM", 12/24 h from the system locale) and its calendar popup (SK3 B, CalendarPopup.qml).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami
import org.skeuopear.clock.private as Clock

PlasmoidItem {
    id: root

    property date now: new Date()
    readonly property bool use12h: Qt.locale().timeFormat(Locale.ShortFormat).toLowerCase().indexOf("a") >= 0
    readonly property string clockText: Qt.locale().toString(now, "ddd") + " " + timeText(now)

    function timeText(d) {
        return Qt.locale().toString(d, use12h ? "h:mm AP" : "HH:mm")
    }

    toolTipMainText: Qt.locale().toString(now, Qt.locale().dateFormat(Locale.LongFormat))
    toolTipSubText: ""
    switchWidth: Kirigami.Units.gridUnit * 1000     // always the compact clock in a panel
    switchHeight: Kirigami.Units.gridUnit * 1000
    preferredRepresentation: compactRepresentation

    Clock.AgendaClient { id: agendaClient }

    // wakes at each minute boundary (no 1 Hz timer)
    Timer {
        id: minuteTimer
        running: true
        repeat: false
        interval: 60000 - (Date.now() % 60000) + 20
        onTriggered: {
            root.now = new Date()
            interval = 60000 - (Date.now() % 60000) + 20
            restart()
        }
    }

    compactRepresentation: MouseArea {
        id: compact
        Layout.minimumWidth: label.implicitWidth + Kirigami.Units.smallSpacing * 2
        Layout.preferredWidth: Layout.minimumWidth
        hoverEnabled: true
        property bool wasExpanded: false
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded
        PC3.Label {
            id: label
            anchors.centerIn: parent
            height: parent.height
            verticalAlignment: Text.AlignVCenter
            text: root.clockText
            textFormat: Text.PlainText
            wrapMode: Text.NoWrap
        }
    }

    fullRepresentation: CalendarPopup {
        agenda: agendaClient
        now: root.now
        use12h: root.use12h
        expanded: root.expanded
        onCloseRequested: root.expanded = false
    }
}
