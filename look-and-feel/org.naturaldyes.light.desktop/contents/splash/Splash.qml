/*
    Natural Dyes Light (Hanok Granite & Hanji) — KDE Plasma 6 Login Splash Screen.
    Matches Plasma 6.8 stage contract (stage 2 fade-in, stage 5 indicator fade-out).
*/
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: root

    property int stage

    gradient: Gradient {
        GradientStop { position: 0.0; color: "#F5F1E8" }
        GradientStop { position: 0.55; color: "#E4DFD5" }
        GradientStop { position: 1.0; color: "#D8D2C6" }
    }

    onStageChanged: {
        if (stage == 2) {
            introAnimation.running = true;
        } else if (stage == 5) {
            outroAnimation.running = true;
        }
    }

    // Subtle soft Indigo & Sappan silk accent washes
    Rectangle {
        width: parent.width * 0.46
        height: parent.height * 0.44
        radius: width * 0.5
        anchors {
            top: parent.top
            right: parent.right
            topMargin: -height * 0.58
            rightMargin: -width * 0.22
        }
        color: Qt.rgba(0.173, 0.341, 0.439, 0.12)
    }

    Rectangle {
        width: parent.width * 0.48
        height: parent.height * 0.45
        radius: width * 0.5
        anchors {
            bottom: parent.bottom
            left: parent.left
            bottomMargin: -height * 0.56
            leftMargin: -width * 0.20
        }
        color: Qt.rgba(0.557, 0.141, 0.149, 0.11)
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Column {
            id: centerBlock
            spacing: Kirigami.Units.largeSpacing * 1.2
            anchors.centerIn: parent

            Image {
                id: emblem
                readonly property real size: Kirigami.Units.gridUnit * 8.5
                width: size
                height: size
                source: "images/natural-dyes-emblem.svg"
                sourceSize.width: size
                sourceSize.height: size
                asynchronous: true
                anchors.horizontalCenter: parent.horizontalCenter
            }

            Column {
                spacing: 4
                anchors.horizontalCenter: parent.horizontalCenter

                Text {
                    text: "Natural Dyes Light"
                    font.family: "Open Sans"
                    font.weight: Font.DemiBold
                    font.pixelSize: Math.round(Kirigami.Units.gridUnit * 1.45)
                    color: "#26211D"
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Hanok Granite & Hanji · KDE Plasma 6"
                    font.family: "Open Sans"
                    font.pixelSize: Math.round(Kirigami.Units.gridUnit * 0.85)
                    color: "#59524B"
                    anchors.horizontalCenter: parent.horizontalCenter
                }
            }
        }

        // Rotating Indigo & Sophora gold silk arc indicator
        Item {
            id: busyIndicator
            width: Kirigami.Units.gridUnit * 2.2
            height: width
            anchors {
                top: centerBlock.bottom
                topMargin: Kirigami.Units.gridUnit * 2.4
                horizontalCenter: parent.horizontalCenter
            }

            Canvas {
                id: spinnerCanvas
                anchors.fill: parent
                antialiasing: true
                onPaint: {
                    var ctx = getContext("2d");
                    ctx.reset();
                    var cx = width / 2;
                    var cy = height / 2;
                    var r = Math.min(cx, cy) - 3;

                    ctx.beginPath();
                    ctx.arc(cx, cy, r, 0, Math.PI * 2);
                    ctx.strokeStyle = Qt.rgba(0.741, 0.714, 0.663, 0.68);
                    ctx.lineWidth = 2.5;
                    ctx.stroke();

                    ctx.beginPath();
                    ctx.arc(cx, cy, r, -Math.PI / 2, Math.PI * 0.25);
                    ctx.strokeStyle = "#2C5770";
                    ctx.lineWidth = 2.8;
                    ctx.lineCap = "round";
                    ctx.stroke();
                }
                Component.onCompleted: requestPaint()
            }

            RotationAnimator on rotation {
                from: 0
                to: 360
                duration: 1800
                loops: Animation.Infinite
                running: Kirigami.Units.longDuration > 1
            }
        }

        // 6-dye horizontal silk accent bar
        Row {
            anchors {
                bottom: parent.bottom
                horizontalCenter: parent.horizontalCenter
                bottomMargin: Kirigami.Units.gridUnit * 2
            }
            spacing: 6

            Rectangle { width: 26; height: 3; radius: 1.5; color: "#2C5770" }
            Rectangle { width: 16; height: 3; radius: 1.5; color: "#A64F0E" }
            Rectangle { width: 20; height: 3; radius: 1.5; color: "#D99B16" }
            Rectangle { width: 16; height: 3; radius: 1.5; color: "#2E6B57" }
            Rectangle { width: 16; height: 3; radius: 1.5; color: "#7C6352" }
            Rectangle { width: 26; height: 3; radius: 1.5; color: "#8E2426" }
        }
    }

    OpacityAnimator {
        id: introAnimation
        running: false
        target: content
        from: 0
        to: 1
        duration: Kirigami.Units.veryLongDuration * 2
        easing.type: Easing.InOutQuad
    }

    OpacityAnimator {
        id: outroAnimation
        running: false
        target: busyIndicator
        from: 1
        to: 0
        duration: Kirigami.Units.longDuration
        easing.type: Easing.InOutQuad
    }
}
