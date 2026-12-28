/*
    Natural Dyes (Plastique 3D) caption button.
    Sculpted raised 3-stop bevel tinted dynamically from the active/inactive
    titlebar colors, with Onion Skin / Sophora gold hover rim, Sappan crimson
    close hover fill, and true inverted bevel when pressed or toggled.
    Uses only QtQuick and org.kde.kwin.decoration. Zero pure white/black/neutral grey.
*/
import QtQuick
import org.kde.kwin.decoration

DecorationButton {
    id: button

    property real size: 20
    property color titleColor: "#2C5770"
    property color titleBlendColor: "#3E6E8A"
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
    readonly property color walnutShadow: "#1D1916"
    readonly property color onionHoverRim: "#E38D38"
    readonly property color sophoraGlint: "#E3AA24"
    readonly property color sappanHoverTop: "#B83839"
    readonly property color sappanHoverMid: "#9B292B"
    readonly property color sappanHoverBot: "#781B1D"
    readonly property color sappanPressTop: "#6A1618"
    readonly property color sappanPressBot: "#8E2426"

    readonly property color baseMid: Qt.tint(
        button.titleColor,
        Qt.rgba(button.titleBlendColor.r, button.titleBlendColor.g, button.titleBlendColor.b, 0.35)
    )

    readonly property color outerBorderColor: {
        if (button.isClose && (button.hovered || button.pressed)) {
            return Qt.darker(button.sappanHoverBot, 1.25);
        }
        if (button.hovered && !button.isSunken) {
            return button.onionHoverRim;
        }
        if (button.isSunken) {
            return Qt.darker(button.titleColor, 1.55);
        }
        return Qt.darker(button.titleColor, button.isActive ? 1.48 : 1.38);
    }

    readonly property color faceTopColor: {
        if (button.isClose && button.pressed) {
            return button.sappanPressTop;
        }
        if (button.isClose && button.hovered) {
            return button.sappanHoverTop;
        }
        if (button.isSunken) {
            return Qt.darker(button.baseMid, 1.28);
        }
        if (button.hovered) {
            return Qt.tint(button.titleBlendColor, Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, 0.28));
        }
        return Qt.tint(button.titleBlendColor, Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, button.isActive ? 0.16 : 0.11));
    }

    readonly property color faceMidColor: {
        if (button.isClose && button.pressed) {
            return button.sappanHoverBot;
        }
        if (button.isClose && button.hovered) {
            return button.sappanHoverMid;
        }
        if (button.isSunken) {
            return Qt.darker(button.baseMid, 1.15);
        }
        if (button.hovered) {
            return Qt.tint(button.baseMid, Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, 0.12));
        }
        return button.baseMid;
    }

    readonly property color faceBottomColor: {
        if (button.isClose && button.pressed) {
            return button.sappanPressBot;
        }
        if (button.isClose && button.hovered) {
            return button.sappanHoverBot;
        }
        if (button.isSunken) {
            return Qt.darker(button.titleColor, 1.04);
        }
        if (button.hovered) {
            return Qt.darker(button.titleColor, 1.12);
        }
        return Qt.darker(button.titleColor, 1.26);
    }

    readonly property color innerTopLeftColor: {
        if (button.isSunken) {
            return Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, 0.42);
        }
        if (button.isClose && button.hovered) {
            return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, 0.50);
        }
        if (button.hovered) {
            return Qt.rgba(button.sophoraGlint.r, button.sophoraGlint.g, button.sophoraGlint.b, 0.55);
        }
        return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, button.isActive ? 0.44 : 0.30);
    }

    readonly property color innerBottomRightColor: {
        if (button.isSunken) {
            return Qt.rgba(button.hanjiHighlight.r, button.hanjiHighlight.g, button.hanjiHighlight.b, 0.24);
        }
        return Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, 0.30);
    }

    readonly property color activeGlyphColor: button.isClose && (button.hovered || button.pressed)
        ? button.hanjiCream
        : button.glyphColor
    readonly property color glyphShadowColor: Qt.rgba(button.walnutShadow.r, button.walnutShadow.g, button.walnutShadow.b, 0.40)

    width: Math.max(20, Math.round(size * 1.12))
    height: size
    opacity: button.enabled ? 1.0 : 0.48

    Behavior on opacity {
        enabled: button.animateButtons && button.animationDuration > 0
        NumberAnimation { duration: button.animationDuration }
    }

    // Sculpted 3D Plastique raised bevel frame
    Rectangle {
        id: frame
        anchors.fill: parent
        radius: 3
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
                position: 0.50
                color: button.faceMidColor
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

        // Inner top 1px bevel highlight (darkens when pressed)
        Rectangle {
            height: 1
            anchors {
                top: parent.top
                left: parent.left
                right: parent.right
                topMargin: 1
                leftMargin: 2
                rightMargin: 2
            }
            color: button.innerTopLeftColor
        }

        // Inner left 1px bevel highlight (darkens when pressed)
        Rectangle {
            width: 1
            anchors {
                top: parent.top
                bottom: parent.bottom
                left: parent.left
                topMargin: 2
                bottomMargin: 2
                leftMargin: 1
            }
            color: button.innerTopLeftColor
        }

        // Inner bottom 1px bevel shadow (lifts slightly when pressed)
        Rectangle {
            height: 1
            anchors {
                bottom: parent.bottom
                left: parent.left
                right: parent.right
                bottomMargin: 1
                leftMargin: 2
                rightMargin: 2
            }
            color: button.innerBottomRightColor
        }

        // Inner right 1px bevel shadow (lifts slightly when pressed)
        Rectangle {
            width: 1
            anchors {
                top: parent.top
                bottom: parent.bottom
                right: parent.right
                topMargin: 2
                bottomMargin: 2
                rightMargin: 1
            }
            color: button.innerBottomRightColor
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
            var lw = Math.max(1.5, Math.min(2.1, s * 0.21));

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
                    ctx.lineWidth = Math.max(1.25, lw * 0.72);
                    ctx.strokeRect(x0 + 0.6, y0 + 0.6, s - 1.2, s - 1.2);
                    ctx.fillRect(x0, y0, s, Math.max(2, Math.round(lw * 1.15)));
                }
                break;
            }
            case DecorationOptions.DecorationButtonClose: {
                var r = half - 0.5;
                ctx.lineWidth = Math.max(1.7, lw * 1.0);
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
                drawGlyph(ctx, button.glyphShadowColor, 0.75, 1.0, width, height);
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
