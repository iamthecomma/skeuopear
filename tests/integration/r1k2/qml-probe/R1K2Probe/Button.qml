import QtQuick
import QtQuick.Templates as T
// R1K2 probe style: unmistakable red buttons = proof the override reached Qt Quick inside the Flatpak.
T.Button { id: c; implicitWidth: Math.max(120, contentItem.implicitWidth + 24); implicitHeight: 34
  background: Rectangle { radius: 6; color: c.down ? "#a11" : "#d33"; border.color: "#fff" }
  contentItem: Text { text: c.text; color: "white"; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter } }
