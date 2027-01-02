import org.kde.plasma.configuration

ConfigModel {
    ConfigCategory {
        name: Qt.locale().name.startsWith("de") ? "Anzeige" : "Display"
        icon: "utilities-system-monitor"
        source: "Settings.qml"
    }
}
