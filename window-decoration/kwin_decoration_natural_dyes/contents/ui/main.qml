/*
    Natural Dyes (Washi / Plastik Low-Profile + Dancheong Ribbons) KWin QML Window Decoration.
    - Active titlebar: Indigo two-zone gradient (deeper right zone)
    - Inactive titlebar: Sappan two-zone gradient (deeper right zone)
    - Transition separator: Sub-Vertical Silk Ribbons (색동, default) using Balanced Natural Dyes
      band palette; Sweeping Ribbon Arcs and Stepped Chevron & Pearl Scallops also selectable
    - Low-profile, flush titlebar-blended caption buttons (matching Plastik / Washi Watercolor)
    - Optional Sophora gold bottom inlay hairline (off by default)
    Works dynamically with both NaturalDyesLight and NaturalDyesDark via [WM] colors.
*/
import QtQuick
import org.kde.kwin.decoration

Decoration {
    id: root
    alpha: true

    ColorHelper {
        id: colorHelper
    }

    DecorationOptions {
        id: options
        deco: decoration
    }

    property int borderSize: decorationSettings.borderSize
    property int titleAlignment: Text.AlignLeft
    property bool coloredBorder: true
    property string motifMode: "silkRibbons"
    property bool showSophoraInlay: false
    property bool showDropShadow: true
    property bool animateButtons: true
    property int animationDuration: 0

    property color titleBarColor: options.titleBarColor
    property color titleBarBlendColor: options.titleBarBlendColor

    // Two-zone light-left -> noticeably deeper right dye titlebar tones
    readonly property color titleLeftStart: root.titleBarBlendColor
    readonly property color titleLeftEnd: Qt.tint(
        root.titleBarBlendColor,
        Qt.rgba(root.titleBarColor.r, root.titleBarColor.g, root.titleBarColor.b, 0.35)
    )
    readonly property color titleRightStart: Qt.darker(root.titleBarColor, 1.28)
    readonly property color titleRightEnd: Qt.darker(root.titleBarColor, 1.50)

    // Natural Dyes non-neutral accent constants
    readonly property color hanjiHighlight: "#F6F2E9"
    readonly property color walnutShadow: "#181411"
    readonly property color sophoraInlay: "#D99B16"
    readonly property color gallnutInlay: "#A88D7A"

    readonly property color borderBaseColor: root.coloredBorder
        ? root.titleBarColor
        : colorHelper.background(decoration.client.active)
    readonly property bool drawShadow: root.showDropShadow && !decoration.client.maximized
    readonly property int buttonSize: Math.max(18, Math.round(caption.implicitHeight + 4))

    Behavior on titleBarColor {
        enabled: root.animationDuration > 0
        ColorAnimation { duration: root.animationDuration }
    }

    Behavior on titleBarBlendColor {
        enabled: root.animationDuration > 0
        ColorAnimation { duration: root.animationDuration }
    }

    function updatePadding() {
        if (root.showDropShadow && !decoration.client.maximized) {
            padding.left = 10;
            padding.right = 10;
            padding.top = 6;
            padding.bottom = 14;
        } else {
            padding.setAllBorders(0);
        }
    }

    function updateTitleHeights() {
        borders.setTitle(topBar.normalHeight);
        maximizedBorders.setTitle(topBar.maximizedHeight);
    }

    function readBorderSize() {
        switch (borderSize) {
        case DecorationOptions.BorderTiny:
            borders.setBorders(3);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderLarge:
            borders.setBorders(6);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderVeryLarge:
            borders.setBorders(10);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderHuge:
            borders.setBorders(14);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderVeryHuge:
            borders.setBorders(20);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderOversized:
            borders.setBorders(28);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderNoSides:
            borders.setBorders(4);
            borders.setSideBorders(2);
            extendedBorders.setSideBorders(2);
            break;
        case DecorationOptions.BorderNone:
            borders.setBorders(1);
            extendedBorders.setBorders(3);
            break;
        case DecorationOptions.BorderNormal:
        default:
            borders.setBorders(4);
            extendedBorders.setAllBorders(0);
            break;
        }
        maximizedBorders.setAllBorders(0);
        updateTitleHeights();
    }

    function readConfig() {
        var alignLeft = decoration.readConfig("titleAlignLeft", true);
        var alignCenter = decoration.readConfig("titleAlignCenter", false);
        var alignRight = decoration.readConfig("titleAlignRight", false);
        if (alignRight) {
            root.titleAlignment = Text.AlignRight;
        } else if (alignCenter) {
            root.titleAlignment = Text.AlignHCenter;
        } else {
            root.titleAlignment = Text.AlignLeft;
        }
        root.coloredBorder = decoration.readConfig("coloredBorder", true);

        var useSilk = decoration.readConfig("motifSilkRibbons", true);
        var useSweeping = decoration.readConfig("motifSweepingArcs", false);
        var useChevron = decoration.readConfig("motifSteppedChevron", false);
        var useClean = decoration.readConfig("motifClean", false);
        if (useClean) {
            root.motifMode = "clean";
        } else if (useChevron) {
            root.motifMode = "steppedChevron";
        } else if (useSweeping) {
            root.motifMode = "sweepingArcs";
        } else if (useSilk) {
            root.motifMode = "silkRibbons";
        } else {
            root.motifMode = "silkRibbons";
        }

        root.showSophoraInlay = decoration.readConfig("showSophoraInlay", false);
        root.showDropShadow = decoration.readConfig("showDropShadow", true);
        root.animateButtons = decoration.readConfig("animateButtons", true);
        root.animationDuration = (decoration.animationsSupported && root.animateButtons) ? 120 : 0;
        updatePadding();
        updateTitleHeights();
    }

    // Layered warm-walnut drop shadow beneath unmaximized windows
    Item {
        id: shadowLayer
        anchors.fill: parent
        visible: root.drawShadow

        Repeater {
            model: [
                { expand: 9, offsetY: 4, alphaActive: 0.05, alphaInactive: 0.03, r: 9 },
                { expand: 7, offsetY: 3, alphaActive: 0.07, alphaInactive: 0.045, r: 7 },
                { expand: 5, offsetY: 3, alphaActive: 0.09, alphaInactive: 0.06, r: 6 },
                { expand: 3, offsetY: 2, alphaActive: 0.12, alphaInactive: 0.08, r: 4 },
                { expand: 1, offsetY: 2, alphaActive: 0.16, alphaInactive: 0.10, r: 3 }
            ]
            delegate: Rectangle {
                x: windowFrame.x - modelData.expand
                y: windowFrame.y - modelData.expand + modelData.offsetY
                width: windowFrame.width + modelData.expand * 2
                height: windowFrame.height + modelData.expand * 2
                radius: modelData.r
                color: Qt.rgba(
                    root.walnutShadow.r,
                    root.walnutShadow.g,
                    root.walnutShadow.b,
                    decoration.client.active ? modelData.alphaActive : modelData.alphaInactive
                )
            }
        }
    }

    // Main beveled window frame
    Rectangle {
        id: windowFrame
        anchors {
            fill: parent
            leftMargin: decoration.client.maximized ? 0 : root.padding.left
            rightMargin: decoration.client.maximized ? 0 : root.padding.right
            topMargin: decoration.client.maximized ? 0 : root.padding.top
            bottomMargin: decoration.client.maximized ? 0 : root.padding.bottom
        }
        color: root.borderBaseColor
        radius: decoration.client.maximized ? 0 : 3
        border.width: decoration.client.maximized ? 0 : 1
        border.color: colorHelper.shade(root.borderBaseColor, ColorHelper.DarkShade, 0.72)

        // Outer top & left specular bevel highlights
        Rectangle {
            visible: !decoration.client.maximized
            width: 1
            anchors {
                left: parent.left
                top: parent.top
                bottom: parent.bottom
                leftMargin: 1
                topMargin: 1
                bottomMargin: 1
            }
            color: Qt.rgba(root.hanjiHighlight.r, root.hanjiHighlight.g, root.hanjiHighlight.b, 0.42)
        }
        Rectangle {
            visible: !decoration.client.maximized
            height: 1
            anchors {
                left: parent.left
                right: parent.right
                top: parent.top
                leftMargin: 1
                rightMargin: 1
                topMargin: 1
            }
            color: Qt.rgba(root.hanjiHighlight.r, root.hanjiHighlight.g, root.hanjiHighlight.b, 0.42)
        }

        // Outer right & bottom bevel shadows
        Rectangle {
            visible: !decoration.client.maximized
            width: 1
            anchors {
                right: parent.right
                top: parent.top
                bottom: parent.bottom
                rightMargin: 1
                topMargin: 1
                bottomMargin: 1
            }
            color: Qt.rgba(root.walnutShadow.r, root.walnutShadow.g, root.walnutShadow.b, 0.28)
        }
        Rectangle {
            visible: !decoration.client.maximized
            height: 1
            anchors {
                left: parent.left
                right: parent.right
                bottom: parent.bottom
                leftMargin: 1
                rightMargin: 1
                bottomMargin: 1
            }
            color: Qt.rgba(root.walnutShadow.r, root.walnutShadow.g, root.walnutShadow.b, 0.28)
        }

        // Titlebar container
        Rectangle {
            id: topBar
            readonly property real normalHeight: titleRow.normalHeight + 4
            readonly property real maximizedHeight: titleRow.maximizedHeight + 2
            readonly property real sepWidth: Math.round(topBar.height * (116.0 / 28.0))
            readonly property real splitX: topBar.width * 0.62

            height: decoration.client.maximized ? maximizedHeight : normalHeight
            anchors {
                left: parent.left
                right: parent.right
                top: parent.top
                leftMargin: decoration.client.maximized ? 0 : 1
                rightMargin: decoration.client.maximized ? 0 : 1
                topMargin: decoration.client.maximized ? 0 : 1
            }
            color: root.titleLeftStart
            clip: true

            // Left titlebar zone (seamless join into separator x=0)
            Rectangle {
                id: titleLeftZone
                x: 0
                width: dancheongSeparator.visible
                    ? Math.max(0, dancheongSeparator.x + 1)
                    : Math.max(0, topBar.splitX)
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                }
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: root.titleLeftStart }
                    GradientStop { position: 1.0; color: root.titleLeftEnd }
                }
            }

            // Right titlebar zone (deeper dye shade, seamless join from separator x=116)
            Rectangle {
                id: titleRightZone
                x: dancheongSeparator.visible
                    ? Math.max(0, dancheongSeparator.x + dancheongSeparator.width - 1)
                    : topBar.splitX
                width: Math.max(0, parent.width - x)
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                }
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: root.titleRightStart }
                    GradientStop { position: 1.0; color: root.titleRightEnd }
                }
            }

            // Dancheong Multi-Color Banded Separator Graphic (Option C: Silk Ribbons default)
            Canvas {
                id: dancheongSeparator
                visible: root.motifMode !== "clean" && topBar.width > 240
                width: topBar.sepWidth
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                    right: parent.right
                    rightMargin: Math.max(rightButtonGroup.width + 14, Math.round(topBar.width * 0.11))
                }
                antialiasing: true
                renderTarget: Canvas.Image

                onPaint: {
                    var ctx = getContext("2d");
                    ctx.reset();
                    ctx.clearRect(0, 0, width, height);

                    var sx = width / 116.0;
                    var sy = height / 28.0;
                    var isAct = decoration.client.active;

                    // Balanced Natural Dyes band palette (zero pure white/black/neutral grey)
                    var p = isAct ? {
                        b1: "#2E6B57", // Dancheong Pine
                        b2: "#E3AA24", // Sophora Gold
                        b3: "#C86D22", // Onion Skin
                        b4: "#9A3D3F", // Sappan Crimson
                        b5: "#9C8472", // Gallnut
                        ink: "#1E262B",
                        chalk: "#F5F1E8",
                        dot: "#F5F1E8",
                        alpha: 0.94
                    } : {
                        b1: "#7C6352", // Gallnut
                        b2: "#C99532", // Muted Sophora
                        b3: "#A85D2B", // Soft Onion
                        b4: "#705378", // Plum
                        b5: "#466E7C", // Muted Indigo-teal
                        ink: "#361D1E",
                        chalk: "#F2E9E4",
                        dot: "#F2E9E4",
                        alpha: 0.80
                    };

                    function cssColor(c) {
                        return "rgb(" + Math.round(c.r * 255) + "," + Math.round(c.g * 255) + "," + Math.round(c.b * 255) + ")";
                    }
                    function poly(pts, fill, alpha) {
                        ctx.save();
                        if (alpha !== undefined) {
                            ctx.globalAlpha = ctx.globalAlpha * alpha;
                        }
                        ctx.fillStyle = fill;
                        ctx.beginPath();
                        ctx.moveTo(pts[0][0], pts[0][1]);
                        for (var i = 1; i < pts.length; i++) {
                            ctx.lineTo(pts[i][0], pts[i][1]);
                        }
                        ctx.closePath();
                        ctx.fill();
                        ctx.restore();
                    }
                    function line(x1, y1, x2, y2, stroke, lw, alpha) {
                        ctx.save();
                        ctx.globalAlpha = ctx.globalAlpha * alpha;
                        ctx.strokeStyle = stroke;
                        ctx.lineWidth = lw;
                        ctx.beginPath();
                        ctx.moveTo(x1, y1);
                        ctx.lineTo(x2, y2);
                        ctx.stroke();
                        ctx.restore();
                    }
                    function dot(cx, cy, r, fill, alpha) {
                        ctx.save();
                        ctx.globalAlpha = ctx.globalAlpha * alpha;
                        ctx.fillStyle = fill;
                        ctx.beginPath();
                        ctx.arc(cx, cy, r, 0, Math.PI * 2);
                        ctx.fill();
                        ctx.restore();
                    }

                    ctx.save();
                    ctx.scale(sx, sy);

                    // Seamless left base fill
                    ctx.fillStyle = cssColor(root.titleLeftEnd);
                    ctx.fillRect(0, 0, 116, 28);

                    if (root.motifMode === "sweepingArcs") {
                        // Option A: Dancheong Sweeping Ribbon Arcs (빛단청)
                        ctx.fillStyle = cssColor(root.titleRightStart);
                        ctx.beginPath();
                        ctx.moveTo(74, 0);
                        ctx.bezierCurveTo(90, 6, 98, 16, 108, 28);
                        ctx.lineTo(116, 28);
                        ctx.lineTo(116, 0);
                        ctx.closePath();
                        ctx.fill();

                        ctx.globalAlpha = p.alpha;
                        function arcBand(xa, xb, fill) {
                            ctx.fillStyle = fill;
                            ctx.beginPath();
                            ctx.moveTo(xa, 0);
                            ctx.bezierCurveTo(xa + 16, 6, xa + 24, 16, xa + 34, 28);
                            ctx.lineTo(xb + 34, 28);
                            ctx.bezierCurveTo(xb + 24, 16, xb + 16, 6, xb, 0);
                            ctx.closePath();
                            ctx.fill();
                        }
                        function arcLine(x0, stroke, lw, a) {
                            ctx.save();
                            ctx.globalAlpha = ctx.globalAlpha * a;
                            ctx.strokeStyle = stroke;
                            ctx.lineWidth = lw;
                            ctx.beginPath();
                            ctx.moveTo(x0, 0);
                            ctx.bezierCurveTo(x0 + 16, 6, x0 + 24, 16, x0 + 34, 28);
                            ctx.stroke();
                            ctx.restore();
                        }
                        arcBand(61, 74, p.b1);
                        arcBand(50, 61, p.b2);
                        arcBand(39, 50, p.b3);
                        arcBand(27, 39, p.b4);
                        arcBand(16, 27, p.b5);
                        arcLine(16, p.chalk, 0.9, 0.72);
                        arcLine(27, p.ink, 0.8, 0.75);
                        arcLine(39, p.ink, 0.8, 0.75);
                        arcLine(50, p.chalk, 0.7, 0.62);
                        arcLine(61, p.ink, 0.85, 0.78);
                        arcLine(74, p.chalk, 0.85, 0.68);
                        dot(88.5, 5.5, 1.25, p.dot, 0.88);
                        dot(99.5, 14.5, 1.25, p.dot, 0.88);
                        dot(108.5, 23.5, 1.15, p.dot, 0.80);
                    } else if (root.motifMode === "steppedChevron") {
                        // Option B: Stepped Dancheong Chevron & Pearl Scallops (운문)
                        poly([[72, -2], [88, 5], [103, 14], [88, 23], [72, 30], [116, 30], [116, -2]], cssColor(root.titleRightStart));

                        ctx.globalAlpha = p.alpha;
                        function chevBand(la, lb, fill) {
                            var ma = la + 17, tipa = la + 34;
                            var mb = lb + 16, tipb = lb + 31;
                            poly([
                                [la, -2], [ma, 5], [tipa, 14], [ma, 23], [la, 30],
                                [lb, 30], [mb, 23], [tipb, 14], [mb, 5], [lb, -2]
                            ], fill);
                        }
                        function chevLine(x0, dx1, dx2, stroke, lw, a) {
                            ctx.save();
                            ctx.globalAlpha = ctx.globalAlpha * a;
                            ctx.strokeStyle = stroke;
                            ctx.lineWidth = lw;
                            ctx.beginPath();
                            ctx.moveTo(x0, -2);
                            ctx.lineTo(x0 + dx1, 5);
                            ctx.lineTo(x0 + dx2, 14);
                            ctx.lineTo(x0 + dx1, 23);
                            ctx.lineTo(x0, 30);
                            ctx.stroke();
                            ctx.restore();
                        }
                        chevBand(58, 72, p.b1);
                        chevBand(46, 58, p.b2);
                        chevBand(35, 46, p.b3);
                        chevBand(23, 35, p.b4);
                        chevBand(12, 23, p.b5);
                        chevLine(12, 16, 32, p.chalk, 0.9, 0.72);
                        chevLine(23, 17, 33, p.ink, 0.85, 0.78);
                        chevLine(35, 16, 33, p.ink, 0.85, 0.78);
                        chevLine(46, 17, 34, p.chalk, 0.75, 0.62);
                        chevLine(58, 17, 34, p.ink, 0.85, 0.80);
                        chevLine(72, 16, 31, p.chalk, 0.95, 0.75);
                        dot(80, 4.2, 1.25, p.dot, 0.90);
                        dot(96, 14, 1.40, p.dot, 0.92);
                        dot(80, 23.8, 1.25, p.dot, 0.90);
                        poly([[34, 14], [29, 11], [24, 14], [29, 17]], p.b2, 0.88);
                    } else {
                        // Option C (Default): Sub-Vertical Silk Ribbons (색동)
                        poly([[82, 0], [116, 0], [116, 28], [73, 28]], cssColor(root.titleRightStart));

                        ctx.globalAlpha = p.alpha;
                        // Narrow lead & trail pinstripe echoes
                        poly([[24, 0], [28, 0], [19, 28], [15, 28]], p.b1, 0.82);
                        // 5 core Balanced Craft natural-dye silk ribbons
                        poly([[32, 0], [44, 0], [35, 28], [23, 28]], p.b5); // Gallnut
                        poly([[44, 0], [56, 0], [47, 28], [35, 28]], p.b4); // Sappan
                        poly([[56, 0], [64, 0], [55, 28], [47, 28]], p.b3); // Onion Skin
                        poly([[64, 0], [70, 0], [61, 28], [55, 28]], p.b2); // Sophora Gold
                        poly([[70, 0], [82, 0], [73, 28], [61, 28]], p.b1); // Dancheong Pine
                        poly([[86, 0], [89.5, 0], [80.5, 28], [77, 28]], p.b2, 0.86);

                        // Crisp dark ink (먹선) & warm hanji chalk (분선) hairlines
                        line(32, 0, 23, 28, p.chalk, 0.9, 0.72);
                        line(44, 0, 35, 28, p.ink, 0.85, 0.78);
                        line(56, 0, 47, 28, p.ink, 0.85, 0.78);
                        line(64, 0, 55, 28, p.chalk, 0.75, 0.65);
                        line(70, 0, 61, 28, p.ink, 0.8, 0.78);
                        line(82, 0, 73, 28, p.chalk, 0.9, 0.75);
                    }

                    ctx.restore();
                }

                onWidthChanged: requestPaint()
                onHeightChanged: requestPaint()
                Connections {
                    target: root
                    function onTitleBarColorChanged() { dancheongSeparator.requestPaint(); }
                    function onTitleBarBlendColorChanged() { dancheongSeparator.requestPaint(); }
                    function onMotifModeChanged() { dancheongSeparator.requestPaint(); }
                }
            }

            // Delicate vertical sheen overlay matching Washi/Plastik
            Rectangle {
                anchors.fill: parent
                gradient: Gradient {
                    GradientStop { position: 0.0; color: Qt.rgba(root.hanjiHighlight.r, root.hanjiHighlight.g, root.hanjiHighlight.b, 0.11) }
                    GradientStop { position: 0.48; color: Qt.rgba(root.walnutShadow.r, root.walnutShadow.g, root.walnutShadow.b, 0.0) }
                    GradientStop { position: 1.0; color: Qt.rgba(root.walnutShadow.r, root.walnutShadow.g, root.walnutShadow.b, 0.08) }
                }
            }

            // Top specular hairline
            Rectangle {
                height: 1
                anchors {
                    top: parent.top
                    left: parent.left
                    right: parent.right
                }
                color: Qt.rgba(root.hanjiHighlight.r, root.hanjiHighlight.g, root.hanjiHighlight.b, decoration.client.maximized ? 0.22 : 0.34)
            }

            // Optional Sophora gold bottom inlay hairline (OFF by default)
            Rectangle {
                visible: root.showSophoraInlay
                height: decoration.client.active ? 2 : 1
                anchors {
                    bottom: parent.bottom
                    bottomMargin: 1
                    left: parent.left
                    right: parent.right
                }
                color: decoration.client.active ? root.sophoraInlay : root.gallnutInlay
            }

            // Bottom 1px dark separator line
            Rectangle {
                height: 1
                anchors {
                    bottom: parent.bottom
                    left: parent.left
                    right: parent.right
                }
                color: colorHelper.shade(root.titleBarColor, ColorHelper.DarkShade, 0.78)
            }

            // Title text and low-profile Plastik/Washi caption button row
            Item {
                id: titleRow
                readonly property real captionHeight: Math.max(root.buttonSize, caption.implicitHeight + 4)
                readonly property int topMargin: decoration.client.maximized ? 1 : 2
                readonly property int bottomMargin: decoration.client.maximized ? 1 : 2
                readonly property real normalHeight: captionHeight + 4
                readonly property real maximizedHeight: captionHeight + 2

                anchors {
                    fill: parent
                    topMargin: titleRow.topMargin
                    bottomMargin: titleRow.bottomMargin
                    leftMargin: decoration.client.maximized ? 5 : 6
                    rightMargin: decoration.client.maximized ? 4 : 5
                }

                ButtonGroup {
                    id: leftButtonGroup
                    spacing: 3
                    explicitSpacer: root.buttonSize
                    menuButton: menuButtonComponent
                    appMenuButton: appMenuButtonComponent
                    minimizeButton: minimizeButtonComponent
                    maximizeButton: maximizeButtonComponent
                    keepBelowButton: keepBelowButtonComponent
                    keepAboveButton: keepAboveButtonComponent
                    helpButton: helpButtonComponent
                    shadeButton: shadeButtonComponent
                    allDesktopsButton: stickyButtonComponent
                    closeButton: closeButtonComponent
                    buttons: options.titleButtonsLeft
                    anchors {
                        left: parent.left
                        verticalCenter: parent.verticalCenter
                    }
                    height: root.buttonSize
                }

                Text {
                    id: captionShadow
                    text: decoration.client.caption
                    textFormat: Text.PlainText
                    font: options.titleFont
                    horizontalAlignment: root.titleAlignment
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideMiddle
                    renderType: Text.NativeRendering
                    color: Qt.rgba(root.walnutShadow.r, root.walnutShadow.g, root.walnutShadow.b, 0.44)
                    anchors {
                        fill: caption
                        leftMargin: 0
                        topMargin: 1
                        rightMargin: 0
                        bottomMargin: -1
                    }
                }

                Text {
                    id: caption
                    text: decoration.client.caption
                    textFormat: Text.PlainText
                    font: options.titleFont
                    horizontalAlignment: root.titleAlignment
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideMiddle
                    renderType: Text.NativeRendering
                    color: options.fontColor

                    Behavior on color {
                        enabled: root.animationDuration > 0
                        ColorAnimation { duration: root.animationDuration }
                    }

                    anchors {
                        left: leftButtonGroup.right
                        right: rightButtonGroup.left
                        verticalCenter: parent.verticalCenter
                        leftMargin: 6
                        rightMargin: 8
                    }
                }

                ButtonGroup {
                    id: rightButtonGroup
                    spacing: 3
                    explicitSpacer: root.buttonSize
                    menuButton: menuButtonComponent
                    appMenuButton: appMenuButtonComponent
                    minimizeButton: minimizeButtonComponent
                    maximizeButton: maximizeButtonComponent
                    keepBelowButton: keepBelowButtonComponent
                    keepAboveButton: keepAboveButtonComponent
                    helpButton: helpButtonComponent
                    shadeButton: shadeButtonComponent
                    allDesktopsButton: stickyButtonComponent
                    closeButton: closeButtonComponent
                    buttons: options.titleButtonsRight
                    anchors {
                        right: parent.right
                        verticalCenter: parent.verticalCenter
                    }
                    height: root.buttonSize
                }

                Component.onCompleted: {
                    decoration.installTitleItem(titleRow);
                }
            }
        }

        // Crisp inner separator line framing client content area
        Rectangle {
            visible: !decoration.client.maximized
            color: "transparent"
            border.width: 1
            border.color: colorHelper.shade(root.borderBaseColor, ColorHelper.DarkShade, 0.55)
            anchors {
                fill: parent
                leftMargin: Math.max(1, root.borders.left - 1)
                rightMargin: Math.max(1, root.borders.right - 1)
                topMargin: Math.max(1, root.borders.top - 1)
                bottomMargin: Math.max(1, root.borders.bottom - 1)
            }
        }
    }

    Component {
        id: minimizeButtonComponent
        PlastiqueCaptionButton {
            buttonType: DecorationOptions.DecorationButtonMinimize
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: maximizeButtonComponent
        PlastiqueCaptionButton {
            objectName: "maximizeButton"
            buttonType: DecorationOptions.DecorationButtonMaximizeRestore
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: closeButtonComponent
        PlastiqueCaptionButton {
            buttonType: DecorationOptions.DecorationButtonClose
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: helpButtonComponent
        PlastiqueCaptionButton {
            buttonType: DecorationOptions.DecorationButtonQuickHelp
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: appMenuButtonComponent
        PlastiqueCaptionButton {
            buttonType: DecorationOptions.DecorationButtonApplicationMenu
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: stickyButtonComponent
        PlastiqueCaptionButton {
            buttonType: DecorationOptions.DecorationButtonOnAllDesktops
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: keepAboveButtonComponent
        PlastiqueCaptionButton {
            buttonType: DecorationOptions.DecorationButtonKeepAbove
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: keepBelowButtonComponent
        PlastiqueCaptionButton {
            buttonType: DecorationOptions.DecorationButtonKeepBelow
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: shadeButtonComponent
        PlastiqueCaptionButton {
            buttonType: DecorationOptions.DecorationButtonShade
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: menuButtonComponent
        MenuButton {
            width: root.buttonSize
            height: root.buttonSize
        }
    }

    Connections {
        target: topBar
        function onNormalHeightChanged() {
            root.updateTitleHeights();
        }
        function onMaximizedHeightChanged() {
            root.updateTitleHeights();
        }
    }

    Connections {
        target: decoration.client
        function onMaximizedChanged() {
            root.updatePadding();
            root.updateTitleHeights();
        }
    }

    Connections {
        target: decoration
        function onConfigChanged() {
            root.readConfig();
        }
    }

    Connections {
        target: decorationSettings
        function onBorderSizeChanged() {
            root.readBorderSize();
        }
    }

    Component.onCompleted: {
        readBorderSize();
        readConfig();
        updatePadding();
        updateTitleHeights();
    }
}
