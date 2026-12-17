// Skeuopear top-bar battery (R3G, user pack R3-2 2026-12-17: option B). Sits just left of the system tray.
// Data: Plasma's own power data (Plasma5Support "powermanagement" engine: the cumulative charge of the batteries that
// power the machine, its state, and whether AC is plugged in). Popup: Plasma's stock Power and Battery applet stays in
// the tray (the layout hides it there) and a click here activates it, so its popup (brightness, power profiles,
// inhibitions) opens as usual; with no stock applet in this panel's tray, a small popup of our own opens instead.
// No battery that powers the machine (a desktop) -> HiddenStatus: the panel hides the widget.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.components as PlasmaComponents3
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCMUtils

PlasmoidItem {
    id: root

    P5Support.DataSource {
        id: pm
        engine: "powermanagement"
        connectedSources: ["Battery", "AC Adapter"]
    }
    readonly property var bat: pm.data["Battery"] || ({})
    readonly property var acData: pm.data["AC Adapter"] || ({})
    readonly property int testPercent: Plasmoid.configuration.testPercent
    readonly property bool testing: testPercent >= 0

    readonly property bool hasBattery: testing || bat["Has Cumulative"] === true
    readonly property int percent: testing ? testPercent : Math.round(bat["Percent"] || 0)
    readonly property bool plugged: acData["Plugged in"] === true
    readonly property string mode: testing ? (Plasmoid.configuration.testMode || "bat")
                                   : bat["State"] === "Charging" ? "chg"
                                   : plugged ? "ac" : "bat"
    readonly property real remainingMsec: Number(bat["Remaining msec"] || 0)

    Plasmoid.status: hasBattery ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus
    Plasmoid.icon: "battery-080"
    preferredRepresentation: compactRepresentation

    function remainingText() {
        if (remainingMsec <= 0)
            return "";
        const m = Math.round(remainingMsec / 60000);
        return i18nc("battery time left: hours, minutes", "%1:%2", Math.floor(m / 60), String(m % 60).padStart(2, "0"));
    }
    function stateText() {
        if (mode === "chg")
            return remainingText() ? i18n("Charging · %1 until full", remainingText()) : i18n("Charging");
        if (mode === "ac")
            return percent >= 100 ? i18n("Fully charged · on power adapter") : i18n("On power adapter, not charging");
        return remainingText() ? i18n("%1 remaining", remainingText()) : i18n("On battery");
    }
    toolTipMainText: i18n("Battery %1%", percent)
    toolTipSubText: stateText()

    // The stock Power and Battery applet inside this panel's system tray, or null.
    function stockBattery() {
        const panel = Plasmoid.containment;
        const list = panel ? (panel.applets || []) : [];
        for (let i = 0; i < list.length; ++i) {
            const tray = list[i];
            if (!tray || tray.pluginName !== "org.kde.plasma.systemtray")
                continue;
            const inner = tray.applets || [];
            for (let j = 0; j < inner.length; ++j)
                if (inner[j] && inner[j].pluginName === "org.kde.plasma.battery")
                    return inner[j];
        }
        return null;
    }
    function openPopup() {
        const stock = stockBattery();
        if (stock) {
            root.expanded = false;
            stock.activated();             // the tray opens (or closes) the stock popup, as a global shortcut would
        } else {
            root.expanded = !root.expanded;
        }
    }

    compactRepresentation: MouseArea {
        id: compact
        Layout.minimumWidth: shape.implicitWidth
        Layout.preferredWidth: shape.implicitWidth
        Layout.maximumWidth: shape.implicitWidth
        Layout.fillHeight: true
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton
        onClicked: root.openPopup()
        BatteryB {
            id: shape
            anchors.verticalCenter: parent.verticalCenter
            percent: root.percent
            mode: root.mode
        }
    }

    // Only when there is no stock applet in the tray to open (removed by the user, or another layout).
    fullRepresentation: ColumnLayout {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 12
        spacing: Kirigami.Units.smallSpacing
        BatteryB {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: implicitWidth * 2
            Layout.preferredHeight: implicitHeight * 2
            transformOrigin: Item.TopLeft
            scale: 2
            percent: root.percent
            mode: root.mode
        }
        PlasmaComponents3.Label {
            Layout.alignment: Qt.AlignHCenter
            text: root.stateText()
        }
        PlasmaComponents3.Button {
            Layout.alignment: Qt.AlignHCenter
            icon.name: "settings-configure"
            text: i18n("Power Management Settings…")
            onClicked: KCMUtils.KCMLauncher.openSystemSettings("kcm_powerdevilprofilesconfig")
        }
    }
}
