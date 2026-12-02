import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Material
import Wisdom

ApplicationWindow {
    id: win
    width: 440
    height: 104
    visible: false
    flags: Qt.FramelessWindowHint
    title: "Wisdom"
    color: "transparent"

    Material.theme: Material.Dark
    Material.accent: theme.accent
    Material.roundedScale: theme.radius

    property bool helpVisible: false
    property color accent: theme.accent
    readonly property color ink: "#e6ebf5"
    readonly property color dim: "#8e8e93"
    // Vowels get their own color, apart from the letters and the focus letter:
    // a soft blue, or a warm tone on themes whose accent is itself blue.
    readonly property bool accentIsBlue: accent.hsvSaturation > 0.25 && accent.hsvHue > 0.45 && accent.hsvHue < 0.75
    readonly property color vowel: accentIsBlue ? "#ffb454" : "#6cc4ff"

    function problemText() {
        if (reader.problem === "empty") return qsTr("No text is selected.")
        if (reader.problem === "tool") return qsTr("The selection could not be read. Is wl-clipboard installed?")
        return ""
    }

    // The help pauses the reading, and leaving it continues where it was.
    property bool pausedForHelp: false
    onHelpVisibleChanged: {
        if (helpVisible && !reader.paused && !reader.finished) { pausedForHelp = true; reader.setPaused(true) }
        else if (!helpVisible && pausedForHelp) { pausedForHelp = false; reader.setPaused(false) }
    }

    Shortcut { sequence: "?"; context: Qt.ApplicationShortcut; onActivated: win.helpVisible = !win.helpVisible }
    Shortcut { sequences: ["Escape", "Q"]; context: Qt.ApplicationShortcut; onActivated: Qt.quit() }
    Shortcut { sequence: "Space"; context: Qt.ApplicationShortcut; onActivated: { win.helpVisible = false; win.pausedForHelp = false; reader.togglePause() } }
    Shortcut { sequence: "R"; context: Qt.ApplicationShortcut; onActivated: { win.helpVisible = false; win.pausedForHelp = false; reader.restart() } }
    Shortcut { sequences: ["Up", "+", "="]; context: Qt.ApplicationShortcut; onActivated: reader.faster() }
    Shortcut { sequences: ["Down", "-"]; context: Qt.ApplicationShortcut; onActivated: reader.slower() }
    Shortcut { sequence: "Right"; context: Qt.ApplicationShortcut; onActivated: reader.nextSentence() }
    Shortcut { sequence: "Left"; context: Qt.ApplicationShortcut; onActivated: reader.previousSentence() }

    // The popup holds the keyboard while it is up, so it must not outstay the
    // text: it closes shortly after the last word, or after its message.
    Timer {
        interval: reader.problem !== "" ? 2500 : 2000
        running: (reader.finished || reader.problem !== "") && !win.helpVisible
        onTriggered: Qt.quit()
    }

    Rectangle {
        anchors.fill: parent
        radius: theme.radius
        color: "#0e0e10"
        border.width: 1
        border.color: "#3a3a3c"

        // Right-to-left languages mirror the labels; the word itself keeps its
        // focus point, which is placed by the painter.
        Item {
            anchors.fill: parent
            LayoutMirroring.enabled: Qt.application.layoutDirection === Qt.RightToLeft
            LayoutMirroring.childrenInherit: true

            WordView {
                anchors.fill: parent
                visible: reader.problem === "" && !win.helpVisible
                word: reader.word
                pivot: reader.pivot
                rightToLeft: reader.rightToLeft
                progress: reader.progress
                finished: reader.finished
                consonantColor: win.ink
                vowelColor: win.vowel
                pivotColor: win.accent
                lineColor: "#3a3a3c"
            }

            Text {
                anchors.centerIn: parent
                width: parent.width - 32
                visible: reader.problem !== "" && !win.helpVisible
                text: win.problemText()
                color: win.ink
                font.pixelSize: 15
                wrapMode: Text.WordWrap
                horizontalAlignment: Text.AlignHCenter
            }

            // Speed in one corner and the way to the keys in the other,
            // quiet enough not to pull the eye off the word.
            Text {
                anchors { top: parent.top; right: parent.right; topMargin: 8; rightMargin: 12 }
                visible: reader.problem === "" && !win.helpVisible
                text: reader.paused ? qsTr("Paused") : qsTr("%1 words per second").arg(reader.wordsPerSecond.toLocaleString(Qt.locale(), 'f', 0))
                color: reader.paused ? win.accent : win.dim
                font.pixelSize: 10
                property string language: translator.language
            }
            Text {
                anchors { bottom: parent.bottom; right: parent.right; bottomMargin: 12; rightMargin: 12 }
                visible: reader.problem === "" && !win.helpVisible
                text: "? " + qsTr("keys")
                color: win.dim
                font.pixelSize: 10
            }

            Flow {
                anchors.centerIn: parent
                width: parent.width - 32
                visible: win.helpVisible
                spacing: 14
                Repeater {
                    model: [
                        { key: "Esc", label: qsTr("close") },
                        { key: "Space", label: qsTr("pause") },
                        { key: "R", label: qsTr("again") },
                        { key: "↑ ↓", label: qsTr("speed") },
                        { key: "← →", label: qsTr("sentence") },
                        { key: "?", label: qsTr("keys") }
                    ]
                    delegate: Row {
                        required property var modelData
                        spacing: 6
                        Text { text: modelData.key; color: win.accent; font.pixelSize: 13; font.bold: true }
                        Text { text: modelData.label; color: win.ink; font.pixelSize: 13 }
                    }
                }
            }
        }
    }
}
