// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// The clock's calendar popup, SK3 answer B "Mês + lista" (pack 2026-12-01-atelier-ui/SK3, b-popup@2x / b-estados@2x):
// month with dots on busy days · next appointment and how long until it · the chosen day and the 6 after it as a list
// (fixed popup size, the list scrolls) · the quick-create field, focused on open (typing/creating = CAL2) · the
// phone-sync status line with the Assistente icon in its corner. States: ok, empty day, offline (last copy + since when),
// no Assistente. Sizes/colours: design/tokens.json (popup_w 300, popup_pad 14, color.popup.*, font.section_header).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami

Item {
    id: pop

    required property var agenda
    required property date now
    required property bool use12h
    required property bool expanded
    signal closeRequested()

    // tokens.json
    readonly property int popupW: 300
    readonly property int pad: 14
    readonly property color separator: "#3a3a3a"
    readonly property color link: "#6d9be3"
    readonly property var accentFace: ["#5aa4fb", "#1f66d1"]
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color dim: Qt.rgba(ink.r, ink.g, ink.b, 0.55)
    readonly property color faint: Qt.rgba(ink.r, ink.g, ink.b, 0.32)
    readonly property color okDot: "#2fbf5b"
    readonly property color warnDot: "#f0a030"

    Layout.minimumWidth: popupW
    Layout.maximumWidth: popupW
    Layout.preferredWidth: popupW
    Layout.minimumHeight: 590
    Layout.maximumHeight: 590
    Layout.preferredHeight: 590

    property date shown: new Date(now.getFullYear(), now.getMonth(), 1)          // month on screen
    property date selected: new Date(now.getFullYear(), now.getMonth(), now.getDate())
    readonly property date today: new Date(now.getFullYear(), now.getMonth(), now.getDate())

    // ---------------------------------------------------------------- helpers
    function key(d) { return Qt.formatDate(d, "yyyy-MM-dd") }
    function iso(d) { return Qt.formatDateTime(d, "yyyy-MM-ddTHH:mm") }
    function addDays(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n) }
    function parse(s) {
        var m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(s || "")
        return m ? new Date(+m[1], +m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0)) : null
    }
    function timeText(d) { return Qt.locale().toString(d, use12h ? "h:mm AP" : "HH:mm") }
    function ringText(hm) {                    // "06:20" -> "6:20" (12 h) / "06:20" (24 h)
        if (!use12h) return hm
        var p = hm.split(":"); var h = (+p[0]) % 12; return (h === 0 ? 12 : h) + ":" + p[1]
    }
    function dayLabel(d) {
        var diff = Math.round((d - today) / 86400000)
        if (diff === 0) return i18nc("calendar day header", "Today")
        if (diff === 1) return i18nc("calendar day header", "Tomorrow")
        if (diff === -1) return i18nc("calendar day header", "Yesterday")
        return Qt.locale().toString(d, "ddd, MMM d")
    }
    function untilText(d) {
        var min = Math.max(1, Math.round((d - now) / 60000))
        if (min < 60) return i18nc("time until the next event", "in %1 min", min)
        var h = Math.floor(min / 60), m = min % 60
        if (h < 48) return m ? i18nc("time until the next event", "in %1 h %2 min", h, m) : i18nc("time until", "in %1 h", h)
        return i18nc("time until the next event", "in %1 days", Math.round(min / 1440))
    }
    function agoText(d) {
        var min = Math.round((now - d) / 60000)
        if (min < 1) return i18nc("phone sync", "just now")
        if (min < 60) return i18nc("phone sync", "%1 min ago", min)
        if (min < 24 * 60) return i18nc("phone sync", "%1 h ago", Math.floor(min / 60))
        return Qt.locale().toString(d, "ddd") + " " + timeText(d)
    }

    // width of the time column: the widest time this locale writes
    TextMetrics { id: timeMetrics; font.pixelSize: 12; text: use12h ? "10:00 AM" : "00:00" }
    TextMetrics { id: allDayMetrics; font.pixelSize: 12; text: i18n("all-day") }
    readonly property real timeW: Math.ceil(Math.max(timeMetrics.advanceWidth, allDayMetrics.advanceWidth)) + 2

    // grid: 5 or 6 weeks from the week holding the 1st (first weekday = the locale's)
    readonly property date gridStart: {
        var first = new Date(shown.getFullYear(), shown.getMonth(), 1)
        var back = (first.getDay() - Qt.locale().firstDayOfWeek + 7) % 7
        return addDays(first, -back)
    }
    readonly property int weeks: {
        var first = new Date(shown.getFullYear(), shown.getMonth(), 1)
        var back = (first.getDay() - Qt.locale().firstDayOfWeek + 7) % 7
        var days = new Date(shown.getFullYear(), shown.getMonth() + 1, 0).getDate()
        return Math.ceil((back + days) / 7)
    }

    // one call covers the grid, the 7 listed days and the next appointment
    function reload() {
        var a = gridStart < selected ? gridStart : selected
        if (today < a) a = today
        var end = addDays(gridStart, 42)
        var e2 = addDays(selected, 7)
        var e3 = addDays(today, 8)
        if (e2 > end) end = e2
        if (e3 > end) end = e3
        agenda.load(iso(a), iso(end))
    }
    onGridStartChanged: reload()
    onSelectedChanged: reload()
    Component.onCompleted: { agenda.refresh(); reload() }
    onExpandedChanged: {
        if (!expanded || isNaN(today.getTime())) return
        shown = new Date(today.getFullYear(), today.getMonth(), 1)
        selected = today
        agenda.refresh()
        reload()
        field.forceActiveFocus()
    }
    // a new day while the popup sits open (or closed): keep "today" right
    onTodayChanged: if (!expanded && !isNaN(today.getTime())) { selected = today; shown = new Date(today.getFullYear(), today.getMonth(), 1) }

    // rows by day
    readonly property var byDay: {
        var map = {}
        var rows = agenda.rows || []
        for (var i = 0; i < rows.length; ++i) {
            var k = rows[i].when.substring(0, 10)
            if (!map[k]) map[k] = []
            map[k].push(rows[i])
        }
        return map
    }
    readonly property var nextEvent: {
        var rows = agenda.rows || []
        for (var i = 0; i < rows.length; ++i) {
            var r = rows[i]
            if (r.kind !== "event" || r.all_day) continue
            var d = parse(r.when)
            if (d > now) return { row: r, at: d }
        }
        return null
    }
    // list items: a header per day, its rows or one "Nothing today" / "Free" line
    readonly property var listItems: {
        var out = []
        for (var i = 0; i < 7; ++i) {
            var d = addDays(selected, i)
            out.push({ type: "head", text: dayLabel(d).toUpperCase() })
            var rows = byDay[key(d)] || []
            if (!rows.length)
                out.push({ type: "free", text: key(d) === key(today) ? i18n("Nothing today") : i18n("Free") })
            for (var j = 0; j < rows.length; ++j)
                out.push({ type: "row", row: rows[j], at: parse(rows[j].when) })
        }
        return out
    }

    readonly property string st: agenda.state
    readonly property var status: agenda.status
    readonly property bool showBanner: st === "offline" || st === "nodata" || st === "absent"

    // ---------------------------------------------------------------- layout
    ColumnLayout {
        anchors.fill: parent
        spacing: 0

        // header: month, arrows, Today
        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: pad; Layout.rightMargin: pad; Layout.topMargin: pad - 4
            spacing: 2
            PC3.Label {
                Layout.fillWidth: true
                text: Qt.locale().standaloneMonthName(shown.getMonth(), Locale.LongFormat) + " " + shown.getFullYear()
                font.pixelSize: 16; font.weight: Font.Bold
                elide: Text.ElideRight
            }
            PC3.ToolButton {
                icon.name: "go-previous"; display: PC3.AbstractButton.IconOnly
                implicitWidth: 22; implicitHeight: 22
                text: i18n("Previous month")
                onClicked: shown = new Date(shown.getFullYear(), shown.getMonth() - 1, 1)
            }
            PC3.ToolButton {
                icon.name: "go-next"; display: PC3.AbstractButton.IconOnly
                implicitWidth: 22; implicitHeight: 22
                text: i18n("Next month")
                onClicked: shown = new Date(shown.getFullYear(), shown.getMonth() + 1, 1)
            }
            PC3.Button {
                text: i18nc("go to today", "Today")
                implicitHeight: 22
                font.pixelSize: 12
                onClicked: { shown = new Date(today.getFullYear(), today.getMonth(), 1); selected = today }
            }
        }

        // offline / no data banner
        Rectangle {
            visible: showBanner
            Layout.fillWidth: true
            Layout.leftMargin: pad; Layout.rightMargin: pad; Layout.topMargin: 10
            implicitHeight: bannerCol.implicitHeight + 12
            radius: 6
            color: "#3a2e1c"
            border.color: "#8a6420"
            RowLayout {
                anchors.fill: parent; anchors.margins: 6; anchors.leftMargin: 9
                spacing: 9
                Rectangle {
                    width: 18; height: 18; radius: 9; color: warnDot
                    Layout.alignment: Qt.AlignVCenter
                    PC3.Label { anchors.centerIn: parent; text: "!"; color: "#2a1d05"; font.weight: Font.Bold; font.pixelSize: 13 }
                }
                ColumnLayout {
                    id: bannerCol
                    Layout.fillWidth: true
                    spacing: 1
                    PC3.Label {
                        Layout.fillWidth: true; elide: Text.ElideRight
                        font.weight: Font.Bold; font.pixelSize: 12
                        text: pop.bannerTitle()
                    }
                    PC3.Label {
                        Layout.fillWidth: true; elide: Text.ElideRight
                        font.pixelSize: 11; color: dim
                        text: pop.bannerText()
                    }
                }
            }
        }

        // weekday letters
        Row {
            Layout.leftMargin: pad; Layout.topMargin: 8
            Repeater {
                model: 7
                PC3.Label {
                    width: (popupW - 2 * pad) / 7
                    horizontalAlignment: Text.AlignHCenter
                    text: Qt.locale().dayName((Qt.locale().firstDayOfWeek + index) % 7, Locale.NarrowFormat)
                    font.pixelSize: 11; font.weight: Font.Bold; color: dim
                }
            }
        }

        // month grid
        Grid {
            id: grid
            Layout.leftMargin: pad; Layout.topMargin: 2
            columns: 7
            readonly property real cellW: (popupW - 2 * pad) / 7
            readonly property real cellH: showBanner ? 27 : 30
            Repeater {
                model: weeks * 7
                Item {
                    id: cell
                    readonly property date day: addDays(gridStart, index)
                    readonly property bool inMonth: day.getMonth() === shown.getMonth()
                    readonly property bool isToday: key(day) === key(today)
                    readonly property bool isSelected: key(day) === key(selected)
                    readonly property var rows: byDay[key(day)] || []
                    width: grid.cellW; height: grid.cellH
                    Rectangle {
                        id: disc
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: 1
                        width: 22; height: 22; radius: 11
                        visible: cell.isToday || cell.isSelected
                        color: "transparent"
                        border.width: cell.isToday ? 0 : 1
                        border.color: Qt.rgba(ink.r, ink.g, ink.b, 0.45)
                        gradient: cell.isToday ? todayGrad : null
                        Gradient {
                            id: todayGrad
                            GradientStop { position: 0; color: accentFace[0] }
                            GradientStop { position: 1; color: accentFace[1] }
                        }
                    }
                    PC3.Label {
                        anchors.centerIn: disc
                        text: cell.day.getDate()
                        font.pixelSize: 13
                        font.weight: cell.isToday ? Font.Bold : Font.Normal
                        color: cell.isToday ? "white" : (cell.inMonth ? ink : faint)
                    }
                    Row {
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: disc.y + disc.height + 1
                        spacing: 2
                        Repeater {
                            model: {
                                var seen = [], out = []
                                for (var i = 0; i < cell.rows.length && out.length < 3; ++i)
                                    if (seen.indexOf(cell.rows[i].color) < 0) { seen.push(cell.rows[i].color); out.push(cell.rows[i].color) }
                                return out
                            }
                            Rectangle { width: 4; height: 4; radius: 2; color: modelData; opacity: cell.inMonth ? 1 : 0.5 }
                        }
                    }
                    MouseArea {
                        anchors.fill: parent
                        onClicked: {
                            selected = cell.day
                            if (!cell.inMonth) shown = new Date(cell.day.getFullYear(), cell.day.getMonth(), 1)
                        }
                    }
                }
            }
        }

        Rectangle { Layout.fillWidth: true; Layout.leftMargin: pad; Layout.rightMargin: pad; Layout.topMargin: 4; implicitHeight: 1; color: separator }

        // next appointment
        RowLayout {
            id: nextRow
            visible: nextEvent !== null
            Layout.fillWidth: true
            Layout.leftMargin: pad; Layout.rightMargin: pad; Layout.topMargin: 9
            spacing: 6
            Rectangle { width: 8; height: 8; radius: 4; color: nextEvent ? nextEvent.row.color : "transparent" }
            PC3.Label {                        // the title gives way first; the time always shows
                id: nextTitle
                Layout.maximumWidth: Math.max(30, popupW - 2 * pad - 8 - nextTime.implicitWidth - nextIn.implicitWidth - 4 * 6)
                elide: Text.ElideRight
                text: nextEvent ? nextEvent.row.title : ""
                font.pixelSize: 13; font.weight: Font.Bold
            }
            PC3.Label {
                id: nextTime
                text: nextEvent ? (key(nextEvent.at) === key(today) ? "" : Qt.locale().toString(nextEvent.at, "ddd") + " ")
                                  + timeText(nextEvent.at) : ""
                font.pixelSize: 12; color: dim
            }
            Item { Layout.fillWidth: true }
            PC3.Label {
                id: nextIn
                text: nextEvent ? untilText(nextEvent.at) : ""
                color: link; font.weight: Font.Bold; font.pixelSize: 13
            }
        }

        // the list: the chosen day and the 6 after it
        Flickable {
            id: flick
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.topMargin: 6
            clip: true
            contentHeight: listCol.implicitHeight + 6
            boundsBehavior: Flickable.StopAtBounds
            PC3.ScrollBar.vertical: PC3.ScrollBar { }
            Column {
                id: listCol
                width: flick.width
                Repeater {
                    model: listItems
                    Item {
                        id: li
                        readonly property var it: modelData
                        readonly property bool past: it.type === "row" && !it.row.all_day && it.at < now
                        width: listCol.width
                        height: it.type === "head" ? 25 : (it.type === "free" ? 22 : 24)
                        // day header
                        PC3.Label {
                            visible: li.it.type === "head"
                            x: pad; anchors.bottom: parent.bottom; anchors.bottomMargin: 3
                            text: li.it.text || ""
                            font.pixelSize: 11; font.weight: Font.Bold; font.letterSpacing: 0.6
                            color: dim
                        }
                        // nothing that day
                        PC3.Label {
                            visible: li.it.type === "free"
                            x: pad + timeW + 18; anchors.verticalCenter: parent.verticalCenter
                            text: li.it.text || ""
                            font.pixelSize: 12; color: dim
                        }
                        // an event or alarm
                        Item {
                            visible: li.it.type === "row"
                            anchors.fill: parent
                            opacity: li.past ? 0.5 : 1
                            PC3.Label {
                                id: tl
                                x: pad + 2; width: timeW
                                anchors.verticalCenter: parent.verticalCenter
                                horizontalAlignment: Text.AlignRight
                                text: li.it.type !== "row" ? "" : (li.it.row.all_day ? i18n("all-day") : timeText(li.it.at))
                                font.pixelSize: 12; color: dim
                            }
                            Item {
                                id: mark
                                x: tl.x + tl.width + 7; width: 12; height: 16
                                anchors.verticalCenter: parent.verticalCenter
                                Rectangle {
                                    visible: li.it.type === "row" && li.it.row.kind !== "alarm"
                                    anchors.centerIn: parent
                                    width: 3; height: 15; radius: 1.5
                                    color: li.it.type === "row" ? li.it.row.color : "transparent"
                                }
                                AlarmGlyph {
                                    visible: li.it.type === "row" && li.it.row.kind === "alarm"
                                    anchors.centerIn: parent
                                    width: 12; height: 12
                                    color: ink
                                }
                            }
                            PC3.Label {
                                x: mark.x + mark.width + 6
                                width: parent.width - x - pad - (rings.visible ? rings.implicitWidth + 8 : 0)
                                anchors.verticalCenter: parent.verticalCenter
                                elide: Text.ElideRight
                                text: li.it.type === "row" ? li.it.row.title : ""
                                font.pixelSize: 13
                            }
                            PC3.Label {
                                id: rings
                                visible: li.it.type === "row" && li.it.row.rings && li.it.row.rings.length > 1
                                anchors.right: parent.right; anchors.rightMargin: pad + 4
                                anchors.verticalCenter: parent.verticalCenter
                                text: visible ? li.it.row.rings.map(ringText).join(" · ") : ""
                                font.pixelSize: 11; color: dim
                            }
                        }
                    }
                }
            }
        }

        // quick-create field (shown and focused; typing/creating = CAL2)
        PC3.TextField {
            id: field
            Layout.fillWidth: true
            Layout.leftMargin: pad; Layout.rightMargin: pad; Layout.topMargin: 6; Layout.bottomMargin: 8
            leftPadding: 26
            placeholderText: i18n("New event or alarm: “dentist fri 3pm”")
            font.pixelSize: 13
            focus: true
            PC3.Label {
                x: 9; anchors.verticalCenter: parent.verticalCenter
                text: "+"; font.pixelSize: 17; color: dim
            }
        }

        Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: separator }

        // status line + Assistente icon in the corner
        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: pad; Layout.rightMargin: pad - 4
            Layout.preferredHeight: 28
            spacing: 6
            Rectangle {
                width: 8; height: 8; radius: 4
                color: st === "ok" ? okDot : (st === "offline" ? warnDot : faint)
            }
            PC3.Label {
                Layout.fillWidth: true
                elide: Text.ElideRight
                font.pixelSize: 12; color: dim
                text: pop.statusText()
            }
            PC3.ToolButton {
                visible: agenda.appInstalled
                implicitWidth: 24; implicitHeight: 24
                icon.name: agenda.appIcon
                icon.width: 18; icon.height: 18
                display: PC3.AbstractButton.IconOnly
                text: i18n("Open Assistente")
                PC3.ToolTip.text: text
                PC3.ToolTip.visible: hovered
                onClicked: { if (agenda.openApp()) pop.closeRequested() }
            }
        }
    }

    function statusTime(s) { var d = parse(s); return d ? timeText(d) : "" }
    function bannerTitle() {
        var r = status.reason || ""
        if (st === "absent") return i18n("Can't reach Assistente")
        if (st === "offline") return r === "unreachable" ? i18n("Can't reach Assistente: Drive is offline") : i18n("Can't read the phone's copy")
        if (r === "nokey") return i18n("This computer has no bridge key yet")
        if (r === "nobridge") return i18n("Assistente has no phone copy here yet")
        return i18n("Can't read the phone's copy")
    }
    function bannerText() {
        if (st === "absent") return agenda.appInstalled ? i18n("Its calendar link isn't set up yet")
                                                        : i18n("Assistente isn't installed here")
        if (st === "offline") return i18n("Showing what the phone sent at %1", statusTime(status.synced))
        var r = status.reason || ""
        if (r === "nokey") return i18n("Add it in Assistente › Chave da ponte…")
        if (r === "nobridge") return i18n("Choose the Drive folder in the Assistente app")
        return i18n("The phone writes it at its next Drive check")
    }
    function statusText() {
        if (st === "ok") { var d = parse(status.synced); return d ? i18n("Phone synced %1", agoText(d)) : i18n("Phone synced") }
        if (st === "offline") return i18n("Offline since %1", statusTime(status.offline_since))
        if (st === "absent") return i18n("Assistente not running")
        if (st === "nodata") return i18n("No phone copy yet")
        return i18n("Checking Assistente…")
    }
}
