/*
    Natural Dyes (Washi / Plastik Low-Profile) caption button.
    Translucent, flush titlebar-blended design matching KDE Plastik and
    Washi Watercolor button relief. Warm Sophora hover rim, Sappan crimson
    close hover, and delicate recessed inner top/left hairlines only when pressed.
    Uses only QtQuick and org.kde.kwin.decoration. Zero pure white/black/neutral grey.
*/
import QtQuick
import org.kde.kwin.decoration

DecorationButton {
    id: button

    property real size: 20
    property color titleColor: "#33607A"
    property color titleBlendColor: "#43738F"
    property color glyphColor: "#F5F1E8"
    property bool animateButtons: true
    property int animationDuration: 120

    readonly property bool isClose: button.buttonType === DecorationOptions.DecorationButtonClose
    readonly property bool isActive: decoration.client.active
    readonly property bool isMaximized: decoration.client.maximized
    readonly property bool isSunken: button.pressed || button.toggled

    // Natural Dyes palette constants (no pure white/black/neutral grey)
    readonly property color hanjiHighlight: "#F6F2E9"
    readonly property color hanjiCream: "#F5F1E8"
    readonly property color walnutShadow: "#181411"
    readonly property color sophoraHoverRim: "#E3AA24"
    readonly property color sappanHoverTop: "#B93F40"
    readonly property color sappanHoverBottom: "#8E2426"
    readonly property color sappanPressTop: "#741B1D"
    readonly property color sappanPressBottom: "#982B2D"

    readonly property color outerBorderColor: {
        if (button.isClose && (button.hovered || button.pressed)) {
            return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, 0.68);
        }
        if (button.isSunken) {
            return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, 0.45);
        }
        if (button.hovered) {
            return Qt.rgba(button.sophoraHoverRim.r, button.sophoraHoverRim.g, button.sophoraHoverRim.b, 0.78);
        }
        return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, button.isActive ? 0.36 : 0.26);
    }

    readonly property color faceTopColor: {
        if (button.isClose && button.pressed) {
            return button.sappanPressTop;
        }
        if (button.isClose && button.hovered) {
            return button.sappanHoverTop;
        }
        if (button.isSunken) {
            return Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, 0.22);
        }
        if (button.hovered) {
            return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, 0.22);
        }
        return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, button.isActive ? 0.10 : 0.07);
    }

    readonly property color faceBottomColor: {
        if (button.isClose && button.pressed) {
            return button.sappanPressBottom;
        }
        if (button.isClose && button.hovered) {
            return button.sappanHoverBottom;
        }
        if (button.isSunken) {
            return Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, 0.10);
        }
        if (button.hovered) {
            return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, 0.08);
        }
        return Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, button.isActive ? 0.05 : 0.04);
    }

    readonly property color activeGlyphColor: button.isClose && (button.hovered || button.pressed)
        ? button.hanjiCream
        : button.glyphColor
    readonly property color glyphShadowColor: Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, 0.28)

    width: size
    height: size
    opacity: button.enabled ? 1.0 : 0.50

    Behavior on opacity {
        enabled: button.animateButtons && button.animationDuration > 0
        NumberAnimation { duration: button.animationDuration }
    }

    // Flush, titlebar-blended low-profile Plastik/Washi frame
    Rectangle {
        id: frame
        anchors.fill: parent
        radius: 2
        border.width: 1
        border.color: button.outerBorderColor

        gradient: Gradient {
            GradientStop {
                position: 0.0
                color: button.faceTopColor
                Behavior on color {
                    enabled: button.animateButtons && button.animationDuration > 0
                    ColorAnimation { duration: button.animationDuration }
                }
            }
            GradientStop {
                position: 1.0
                color: button.faceBottomColor
                Behavior on color {
                    enabled: button.animateButtons && button.animationDuration > 0
                    ColorAnimation { duration: button.animationDuration }
                }
            }
        }

        Behavior on border.color {
            enabled: button.animateButtons && button.animationDuration > 0
            ColorAnimation { duration: button.animationDuration }
        }

        // Delicate recessed inner top hairline only when pressed or toggled
        Rectangle {
            visible: button.isSunken
            height: 1
            anchors {
                top: parent.top
                left: parent.left
                right: parent.right
                topMargin: 1
                leftMargin: 1
                rightMargin: 1
            }
            color: Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, 0.26)
        }

        // Delicate recessed inner left hairline only when pressed or toggled
        Rectangle {
            visible: button.isSunken
            width: 1
            anchors {
                top: parent.top
                bottom: parent.bottom
                left: parent.left
                topMargin: 1
                bottomMargin: 1
                leftMargin: 1
            }
            color: Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, 0.26)
        }
    }

    // Crisp vector glyphs drawn in QML Canvas
    Canvas {
        id: glyphCanvas
        anchors.fill: parent
        antialiasing: true
        renderTarget: Canvas.Image

        function drawGlyph(ctx, strokeColor, offsetX, offsetY, w, h) {
            var cx = w / 2 + offsetX;
            var cy = h / 2 + offsetY;
            var s = Math.max(7, Math.round(Math.min(w, h) * 0.44));
            var half = Math.floor(s / 2);
            var lw = Math.max(1.4, Math.min(2.0, s * 0.20));

            ctx.strokeStyle = strokeColor;
            ctx.fillStyle = strokeColor;
            ctx.lineWidth = lw;
            ctx.lineCap = "square";
            ctx.lineJoin = "miter";

            switch (button.buttonType) {
            case DecorationOptions.DecorationButtonMinimize: {
                var barY = Math.round(cy + half - lw / 2);
                ctx.fillRect(Math.round(cx - half), Math.round(barY - lw * 0.55), s, Math.max(2, Math.round(lw * 1.1)));
                break;
            }
            case DecorationOptions.DecorationButtonMaximizeRestore: {
                if (button.isMaximized) {
                    var bw = Math.max(5, s - 2);
                    var bh = Math.max(4, s - 2);
                    var backX = Math.round(cx - half + 2);
                    var backY = Math.round(cy - half);
                    var frontX = Math.round(cx - half);
                    var frontY = Math.round(cy - half + 2);

                    ctx.lineWidth = 1.25;
                    ctx.beginPath();
                    ctx.moveTo(backX, frontY);
                    ctx.lineTo(backX, backY);
                    ctx.lineTo(backX + bw, backY);
                    ctx.lineTo(backX + bw, backY + bh);
                    ctx.lineTo(frontX + bw, backY + bh);
                    ctx.stroke();
                    ctx.fillRect(backX, backY, bw, 2);

                    ctx.strokeRect(frontX + 0.5, frontY + 0.5, bw - 1, bh - 1);
                    ctx.fillRect(frontX, frontY, bw, 2);
                } else {
                    var x0 = Math.round(cx - half);
                    var y0 = Math.round(cy - half);
                    ctx.lineWidth = Math.max(1.2, lw * 0.72);
                    ctx.strokeRect(x0 + 0.6, y0 + 0.6, s - 1.2, s - 1.2);
                    ctx.fillRect(x0, y0, s, Math.max(2, Math.round(lw * 1.12)));
                }
                break;
            }
            case DecorationOptions.DecorationButtonClose: {
                var r = half - 0.5;
                ctx.lineWidth = Math.max(1.6, lw * 1.0);
                ctx.lineCap = "round";
                ctx.beginPath();
                ctx.moveTo(cx - r, cy - r);
                ctx.lineTo(cx + r, cy + r);
                ctx.moveTo(cx + r, cy - r);
                ctx.lineTo(cx - r, cy + r);
                ctx.stroke();
                break;
            }
            case DecorationOptions.DecorationButtonQuickHelp: {
                ctx.font = "bold " + Math.max(10, Math.round(s * 1.25)) + "px sans-serif";
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillText("?", cx, cy + 0.5);
                break;
            }
            case DecorationOptions.DecorationButtonApplicationMenu: {
                var barH = Math.max(1.5, lw * 0.85);
                var xStart = Math.round(cx - half);
                ctx.fillRect(xStart, Math.round(cy - half + 0.5), s, barH);
                ctx.fillRect(xStart, Math.round(cy - barH / 2), s, barH);
                ctx.fillRect(xStart, Math.round(cy + half - barH - 0.5), s, barH);
                break;
            }
            case DecorationOptions.DecorationButtonOnAllDesktops: {
                var pr = Math.max(2.5, half * 0.72);
                ctx.lineWidth = 1.4;
                ctx.beginPath();
                ctx.arc(cx, cy, pr, 0, Math.PI * 2);
                if (button.toggled) {
                    ctx.fill();
                } else {
                    ctx.stroke();
                }
                ctx.beginPath();
                ctx.arc(cx, cy, Math.max(1.2, pr * 0.35), 0, Math.PI * 2);
                ctx.fill();
                break;
            }
            case DecorationOptions.DecorationButtonKeepAbove: {
                var topY = Math.round(cy - half + 1);
                ctx.fillRect(Math.round(cx - half), topY, s, Math.max(1.5, Math.round(lw * 0.8)));
                ctx.lineWidth = Math.max(1.4, lw * 0.82);
                ctx.lineCap = "round";
                ctx.lineJoin = "round";
                ctx.beginPath();
                ctx.moveTo(cx - half + 1, cy + half - 1);
                ctx.lineTo(cx, cy - 0.5);
                ctx.lineTo(cx + half - 1, cy + half - 1);
                ctx.stroke();
                break;
            }
            case DecorationOptions.DecorationButtonKeepBelow: {
                var botY = Math.round(cy + half - Math.max(1.5, Math.round(lw * 0.8)));
                ctx.fillRect(Math.round(cx - half), botY, s, Math.max(1.5, Math.round(lw * 0.8)));
                ctx.lineWidth = Math.max(1.4, lw * 0.82);
                ctx.lineCap = "round";
                ctx.lineJoin = "round";
                ctx.beginPath();
                ctx.moveTo(cx - half + 1, cy - half + 1);
                ctx.lineTo(cx, cy + 0.5);
                ctx.lineTo(cx + half - 1, cy - half + 1);
                ctx.stroke();
                break;
            }
            case DecorationOptions.DecorationButtonShade: {
                var shY = Math.round(cy - half + 1);
                ctx.fillRect(Math.round(cx - half), shY, s, Math.max(1.5, Math.round(lw * 0.8)));
                ctx.lineWidth = Math.max(1.4, lw * 0.82);
                ctx.lineCap = "round";
                ctx.lineJoin = "round";
                ctx.beginPath();
                if (button.toggled) {
                    ctx.moveTo(cx - half + 1, cy + 0.5);
                    ctx.lineTo(cx, cy + half - 1);
                    ctx.lineTo(cx + half - 1, cy + 0.5);
                } else {
                    ctx.moveTo(cx - half + 1, cy + half - 1);
                    ctx.lineTo(cx, cy + 0.5);
                    ctx.lineTo(cx + half - 1, cy + half - 1);
                }
                ctx.stroke();
                break;
            }
            default:
                break;
            }
        }

        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);

            var pressShift = button.isSunken ? 1 : 0;
            if (!button.isSunken) {
                drawGlyph(ctx, button.glyphShadowColor, 0.75, 0.85, width, height);
            }
            drawGlyph(ctx, button.activeGlyphColor, pressShift * 0.5, pressShift * 0.5, width, height);
        }
    }

    onWidthChanged: glyphCanvas.requestPaint()
    onHeightChanged: glyphCanvas.requestPaint()
    onHoveredChanged: glyphCanvas.requestPaint()
    onPressedChanged: glyphCanvas.requestPaint()
    onToggledChanged: glyphCanvas.requestPaint()
    onActiveGlyphColorChanged: glyphCanvas.requestPaint()
    onIsActiveChanged: glyphCanvas.requestPaint()
    onIsMaximizedChanged: glyphCanvas.requestPaint()

    Component.onCompleted: {
        if (button.buttonType === DecorationOptions.DecorationButtonQuickHelp) {
            visible = Qt.binding(function() { return decoration.client.providesContextHelp; });
        } else if (button.buttonType === DecorationOptions.DecorationButtonApplicationMenu) {
            visible = Qt.binding(function() { return decoration.client.hasApplicationMenu; });
        }
        glyphCanvas.requestPaint();
    }
}
