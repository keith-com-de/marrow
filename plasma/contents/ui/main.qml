// Marrow in the panel of KDE Plasma: names, numbers and lines of marrow that fill up.
// The numbers come from KDE's own ksystemstats, so this runs without any program of Marrow.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.ksysguard.sensors as Sensors
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as Support
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root

    readonly property bool de: Qt.locale().name.startsWith("de")
    readonly property bool upright: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property bool bright: Kirigami.Theme.backgroundColor.hslLightness > 0.5

    readonly property var items: [
        { on: Plasmoid.configuration.cpu, name: "CPU", ink: bright ? "#c41e10" : "#ff5a4d", text: percent(cpu.value), full: part(cpu.value) },
        { on: Plasmoid.configuration.memory, name: "RAM", ink: bright ? "#0b7a45" : "#6fe3a5", text: percent(memory.value), full: part(memory.value) },
        { on: Plasmoid.configuration.disk, name: "Disk", ink: bright ? "#8f5f00" : "#fbb724", text: rate(sum(read.value, written.value)), full: doublings(sum(read.value, written.value)) },
        { on: Plasmoid.configuration.network, name: de ? "Netz" : "Net", ink: bright ? "#1263a8" : "#62b6f7", text: rate(sum(down.value, up.value)), full: doublings(sum(down.value, up.value)) }
    ].filter(i => i.on)

    function known(v) { return typeof v === "number" && isFinite(v) }
    function sum(a, b) { return known(a) && known(b) ? a + b : undefined }
    function part(v) { return known(v) ? Math.max(0, Math.min(1, v / 100)) : 0 }
    function percent(v) { return known(v) ? Math.round(v) + " %" : "–" }
    function rate(v) {
        if (!known(v)) return "–"
        let n = v / 1024, unit = "KB/s"
        if (n >= 999.5) { n /= 1024; unit = "MB/s" }
        if (n >= 999.5) { n /= 1024; unit = "GB/s" }
        return (unit !== "KB/s" && n < 9.95 ? n.toLocaleString(Qt.locale(), "f", 1) : Math.round(n)) + " " + unit
    }
    // As in the icons: each doubling between 16 KB/s and 256 MB/s counts the same.
    function doublings(v) { return known(v) && v > 16384 ? Math.min(1, Math.log2(v / 16384) / 14) : 0 }

    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 2000; enabled: Plasmoid.configuration.cpu }
    Sensors.Sensor { id: memory; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000; enabled: Plasmoid.configuration.memory }
    Sensors.Sensor { id: read; sensorId: "disk/all/read"; updateRateLimit: 2000; enabled: Plasmoid.configuration.disk }
    Sensors.Sensor { id: written; sensorId: "disk/all/write"; updateRateLimit: 2000; enabled: Plasmoid.configuration.disk }
    Sensors.Sensor { id: down; sensorId: "network/all/download"; updateRateLimit: 2000; enabled: Plasmoid.configuration.network }
    Sensors.Sensor { id: up; sensorId: "network/all/upload"; updateRateLimit: 2000; enabled: Plasmoid.configuration.network }

    // Always the same line, nothing from outside gets into it.
    Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: source => disconnectSource(source)
        function openWindow() { connectSource("\"$HOME/.local/bin/marrow-window\" > /dev/null 2>&1") }
    }

    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    toolTipMainText: "Marrow"
    toolTipSubText: items.map(i => i.name + "  " + i.text).join("\n")
    preferredRepresentation: fullRepresentation

    fullRepresentation: MouseArea {
        Layout.minimumWidth: upright ? 0 : grid.implicitWidth + 2 * Kirigami.Units.smallSpacing
        Layout.preferredWidth: Layout.minimumWidth
        Layout.maximumWidth: upright ? Infinity : Layout.minimumWidth
        Layout.minimumHeight: upright ? grid.implicitHeight : 0
        Layout.preferredHeight: grid.implicitHeight
        onClicked: shell.openWindow()

        GridLayout {
            id: grid
            anchors.centerIn: parent
            columns: root.upright ? 1 : Math.max(1, root.items.length)
            columnSpacing: Kirigami.Units.largeSpacing
            rowSpacing: Kirigami.Units.smallSpacing

            Repeater {
                model: root.items.length
                ColumnLayout {
                    id: cell
                    required property int index
                    readonly property var item: root.items[index] ?? { name: "", text: "", ink: "gray", full: 0 }
                    spacing: 2

                    GridLayout {
                        columns: root.upright ? 1 : 2
                        columnSpacing: Kirigami.Units.smallSpacing
                        rowSpacing: 0
                        Text {
                            text: cell.item.name
                            color: cell.item.ink
                            font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.smallFont.pointSize; bold: true }
                        }
                        Text {
                            // As wide as its longest text, so that the panel does not move.
                            Layout.minimumWidth: root.upright ? 0 : widest.advanceWidth
                            horizontalAlignment: Text.AlignRight
                            text: cell.item.text
                            color: Kirigami.Theme.textColor
                            font: widest.font
                            TextMetrics {
                                id: widest
                                font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.smallFont.pointSize; bold: true; features: { "tnum": 1 } }
                                text: cell.index < 0 || cell.item.text.endsWith("%") ? "100 %" : "888 MB/s"
                            }
                        }
                    }
                    Rectangle {
                        Layout.fillWidth: true
                        implicitHeight: 3
                        radius: 1.5
                        color: Qt.alpha(cell.item.ink, 0.25)
                        Rectangle {
                            height: parent.height
                            radius: parent.radius
                            width: Math.round(parent.width * cell.item.full)
                            color: cell.item.ink
                        }
                    }
                }
            }
        }
    }
}
