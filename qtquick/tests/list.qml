// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// R1F2 test page: a Kirigami ScrollablePage with a long ListView (header + sections), as System Settings lists are
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
Kirigami.ApplicationWindow {
    width: 640; height: 700; visible: true; title: "R1F2 list"
    pageStack.initialPage: Kirigami.ScrollablePage {
        title: "Long list"
        ListView {
            objectName: "r1f2list"
            model: 300
            header: QQC2.Label { text: "Header (scrolls with the list)"; padding: 12 }
            section.property: "modelData"
            section.criteria: ViewSection.FullString
            delegate: QQC2.ItemDelegate { width: ListView.view.width; text: "Row " + index + (index % 25 == 0 ? "  — every 25th row" : "") }
        }
    }
}
