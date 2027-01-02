import QtQuick
import QtQuick.Controls as Controls
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami

KCM.SimpleKCM {
    property alias cfg_cpu: cpu.checked
    property alias cfg_memory: memory.checked
    property alias cfg_disk: disk.checked
    property alias cfg_network: network.checked
    readonly property bool de: Qt.locale().name.startsWith("de")

    Kirigami.FormLayout {
        Controls.CheckBox { id: cpu; text: de ? "Prozessor" : "Processor" }
        Controls.CheckBox { id: memory; text: de ? "Arbeitsspeicher" : "Memory" }
        Controls.CheckBox { id: disk; text: de ? "Datenträger" : "Disk" }
        Controls.CheckBox { id: network; text: de ? "Netzwerk" : "Network" }
    }
}
