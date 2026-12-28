/*
    Natural Dyes (Plastique 3D) KWin QML Window Decoration.
    - Active titlebar: Indigo two-zone Whistler gradient + 2px Sophora gold bottom inlay
    - Inactive titlebar: Sappan two-zone Whistler gradient + 1px Gallnut bottom inlay
    - Selectable transition motif: Hanok Lattice (창살, default), Whistler Silk Scatter, or Clean Inlay
    - Sculpted 3D Plastique raised bevel caption buttons with Sappan close hover
    - Colored beveled window borders and soft warm-walnut drop shadow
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
    property string motifMode: "hanokLattice"
    property bool showSophoraInlay: true
    property bool showDropShadow: true
    property bool animateButtons: true
    property int animationDuration: 0

    property color titleBarColor: options.titleBarColor
    property color titleBarBlendColor: options.titleBarBlendColor

    // Two-zone light-left -> dark-right natural dye titlebar tones
    readonly property color titleLeftStart: root.titleBarBlendColor
    readonly property color titleLeftEnd: Qt.tint(
        root.titleBarBlendColor,
        Qt.rgba(root.titleBarColor.r, root.titleBarColor.g, root.titleBarColor.b, 0.35)
    )
    readonly property color titleMidTone: root.titleBarColor
    readonly property color titleRightStart: Qt.darker(root.titleBarColor, 1.14)
    readonly property color titleRightEnd: Qt.darker(root.titleBarColor, 1.32)

    // Natural Dyes non-neutral accent constants
    readonly property color hanjiHighlight: "#F6F2E9"
    readonly property color walnutShadow: "#181411"
    readonly property color sophoraInlay: "#D99B16"
    readonly property color sophoraBright: "#E3AA24"
    readonly property color gallnutInlay: "#A88D7A"

    readonly property color borderBaseColor: root.coloredBorder
        ? root.titleBarColor
        : colorHelper.background(decoration.client.active)
    readonly property bool drawShadow: root.showDropShadow && !decoration.client.maximized
    readonly property int buttonSize: Math.max(19, Math.round(caption.implicitHeight + 5))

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
        var useLattice = decoration.readConfig("motifHanokLattice", true);
        var useWhistler = decoration.readConfig("motifWhistler", false);
        var useClean = decoration.readConfig("motifCleanInlay", false);
        if (useClean) {
            root.motifMode = "cleanInlay";
        } else if (useWhistler) {
            root.motifMode = "whistler";
        } else if (useLattice) {
            root.motifMode = "hanokLattice";
        } else {
            root.motifMode = "hanokLattice";
        }
        root.showSophoraInlay = decoration.readConfig("showSophoraInlay", true);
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
            readonly property real normalHeight: titleRow.normalHeight + 5
            readonly property real maximizedHeight: titleRow.maximizedHeight + 3
            readonly property int mosaicRows: 5
            readonly property int mosaicCols: 10
            readonly property int cellWidth: Math.max(5, Math.round(topBar.height / topBar.mosaicRows))
            readonly property int mosaicWidth: topBar.mosaicCols * topBar.cellWidth
            readonly property int latticeWidth: Math.max(66, Math.round(topBar.height * 2.8))
            readonly property real splitX: hanokLattice.visible
                ? (hanokLattice.x + hanokLattice.width * 0.5)
                : (whistlerBlocks.visible
                    ? (whistlerBlocks.x + whistlerBlocks.width * 0.5)
                    : (topBar.width * 0.60))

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

            // Left titlebar zone (lighter dye wash)
            Rectangle {
                id: titleLeftZone
                x: 0
                width: Math.max(0, topBar.splitX)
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

            // Right titlebar zone (deeper dye shade)
            Rectangle {
                id: titleRightZone
                x: topBar.splitX
                width: Math.max(0, parent.width - topBar.splitX)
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

            // Motif 1 (Default): Korean Hanok Lattice (창살 / changsal) geometric fretwork divider
            Canvas {
                id: hanokLattice
                visible: root.motifMode === "hanokLattice" && topBar.width > 240
                width: topBar.latticeWidth
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                    right: parent.right
                    rightMargin: Math.max(rightButtonGroup.width + 18, Math.round(topBar.width * 0.14))
                }
                antialiasing: false
                renderTarget: Canvas.Image

                onPaint: {
                    var ctx = getContext("2d");
                    ctx.reset();
                    ctx.clearRect(0, 0, width, height);

                    var cols = 6;
                    var rows = 3;
                    var cellW = width / cols;
                    var cellH = height / rows;
                    var isAct = decoration.client.active;

                    var barColor = Qt.darker(root.titleBarColor, 1.42);
                    var lightBar = Qt.tint(root.titleBarBlendColor, Qt.rgba(root.hanjiHighlight.r, root.hanjiHighlight.g, root.hanjiHighlight.b, 0.35));
                    var inlay = isAct ? root.sophoraBright : root.gallnutInlay;

                    function rgba(c, a) {
                        return "rgba(" + Math.round(c.r * 255) + "," + Math.round(c.g * 255) + "," + Math.round(c.b * 255) + "," + a + ")";
                    }

                    // Draw stepped Korean changsal horizontal & vertical lattice bars fading at left/right edges
                    for (var r = 0; r < rows; r++) {
                        for (var c = 0; c < cols; c++) {
                            var cx = Math.round(c * cellW);
                            var cy = Math.round(r * cellH);
                            var cw = Math.round((c + 1) * cellW) - cx;
                            var ch = Math.round((r + 1) * cellH) - cy;
                            var centerDist = Math.abs((c + 0.5) - cols / 2) / (cols / 2);
                            var fade = Math.max(0.18, 1.0 - centerDist * 0.72);

                            // Alternating translucent fill panes to echo papered changsal windows
                            if ((r + c) % 2 === 0 && c >= 1 && c <= 4) {
                                ctx.fillStyle = rgba(c >= 3 ? root.titleRightStart : root.titleLeftEnd, (isAct ? 0.24 : 0.20) * fade);
                                ctx.fillRect(cx + 1, cy + 1, cw - 2, ch - 2);
                            }

                            // Skip outermost corner bars for an organic stepped silhouette
                            if ((c === 0 && r === 0) || (c === cols - 1 && r === rows - 1)) {
                                continue;
                            }

                            // Dark lattice rib frame
                            ctx.strokeStyle = rgba(barColor, (isAct ? 0.50 : 0.42) * fade);
                            ctx.lineWidth = 1;
                            ctx.strokeRect(cx + 0.5, cy + 0.5, cw - 1, ch - 1);

                            // Delicate diagonal inner fret on center columns
                            if (c === 2 || c === 3) {
                                ctx.strokeStyle = rgba(lightBar, (isAct ? 0.36 : 0.26) * fade);
                                ctx.beginPath();
                                if ((r + c) % 2 === 0) {
                                    ctx.moveTo(cx + 2, cy + ch - 2);
                                    ctx.lineTo(cx + cw - 2, cy + 2);
                                } else {
                                    ctx.moveTo(cx + 2, cy + 2);
                                    ctx.lineTo(cx + cw - 2, cy + ch - 2);
                                }
                                ctx.stroke();
                            }
                        }
                    }

                    // Crisp Sophora gold / Gallnut diamond knots at central intersections
                    var knotRows = [1, 2];
                    var knotCols = [2, 3, 4];
                    for (var kr = 0; kr < knotRows.length; kr++) {
                        for (var kc = 0; kc < knotCols.length; kc++) {
                            var kx = Math.round(knotCols[kc] * cellW);
                            var ky = Math.round(knotRows[kr] * cellH);
                            var isCenter = (knotCols[kc] === 3);
                            var rad = isCenter ? 2.6 : 1.9;
                            ctx.fillStyle = rgba(inlay, isAct ? (isCenter ? 0.88 : 0.56) : (isCenter ? 0.65 : 0.40));
                            ctx.beginPath();
                            ctx.moveTo(kx, ky - rad);
                            ctx.lineTo(kx + rad, ky);
                            ctx.lineTo(kx, ky + rad);
                            ctx.lineTo(kx - rad, ky);
                            ctx.closePath();
                            ctx.fill();
                        }
                    }
                }

                onWidthChanged: requestPaint()
                onHeightChanged: requestPaint()
                Connections {
                    target: root
                    function onTitleBarColorChanged() { hanokLattice.requestPaint(); }
                    function onTitleBarBlendColorChanged() { hanokLattice.requestPaint(); }
                    function onMotifModeChanged() { hanokLattice.requestPaint(); }
                }
            }

            // Motif 2: Whistler translucent silk pixel-block scatter across the seam
            Item {
                id: whistlerBlocks
                visible: root.motifMode === "whistler" && topBar.width > 200
                width: topBar.mosaicWidth
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                    right: parent.right
                    rightMargin: Math.max(rightButtonGroup.width + 20, Math.round(topBar.width * 0.16))
                }

                Repeater {
                    model: [
                        { row: 0, col: 1, kind: "highlight", a: 0.18 },
                        { row: 0, col: 3, kind: "mid",       a: 0.82 },
                        { row: 0, col: 4, kind: "dark",      a: 0.90 },
                        { row: 0, col: 5, kind: "light",     a: 0.84 },
                        { row: 0, col: 6, kind: "mid",       a: 0.78 },
                        { row: 0, col: 8, kind: "deep",      a: 0.55 },
                        { row: 1, col: 0, kind: "mid",       a: 0.35 },
                        { row: 1, col: 2, kind: "mid",       a: 0.68 },
                        { row: 1, col: 3, kind: "dark",      a: 0.72 },
                        { row: 1, col: 4, kind: "sophora",   a: 0.78 },
                        { row: 1, col: 5, kind: "mid",       a: 0.76 },
                        { row: 1, col: 6, kind: "light",     a: 0.82 },
                        { row: 1, col: 7, kind: "light",     a: 0.45 },
                        { row: 2, col: 1, kind: "mid",       a: 0.44 },
                        { row: 2, col: 2, kind: "highlight", a: 0.22 },
                        { row: 2, col: 3, kind: "dark",      a: 0.86 },
                        { row: 2, col: 4, kind: "mid",       a: 0.88 },
                        { row: 2, col: 5, kind: "light",     a: 0.90 },
                        { row: 2, col: 7, kind: "mid",       a: 0.60 },
                        { row: 2, col: 9, kind: "light",     a: 0.28 },
                        { row: 3, col: 0, kind: "highlight", a: 0.16 },
                        { row: 3, col: 2, kind: "dark",      a: 0.52 },
                        { row: 3, col: 4, kind: "dark",      a: 0.92 },
                        { row: 3, col: 5, kind: "sophora",   a: 0.72 },
                        { row: 3, col: 6, kind: "mid",       a: 0.84 },
                        { row: 3, col: 8, kind: "light",     a: 0.34 },
                        { row: 4, col: 1, kind: "mid",       a: 0.28 },
                        { row: 4, col: 3, kind: "mid",       a: 0.76 },
                        { row: 4, col: 4, kind: "dark",      a: 0.88 },
                        { row: 4, col: 5, kind: "light",     a: 0.86 },
                        { row: 4, col: 6, kind: "deep",      a: 0.48 },
                        { row: 4, col: 7, kind: "light",     a: 0.40 },
                        { row: 4, col: 9, kind: "deep",      a: 0.38 }
                    ]
                    delegate: Rectangle {
                        readonly property int rowTop: Math.round(modelData.row * whistlerBlocks.height / topBar.mosaicRows)
                        readonly property int rowBottom: Math.round((modelData.row + 1) * whistlerBlocks.height / topBar.mosaicRows)
                        x: modelData.col * topBar.cellWidth
                        y: rowTop
                        width: topBar.cellWidth
                        height: Math.max(1, rowBottom - rowTop)
                        color: {
                            if (modelData.kind === "dark") {
                                return Qt.rgba(root.titleRightStart.r, root.titleRightStart.g, root.titleRightStart.b, modelData.a);
                            }
                            if (modelData.kind === "deep") {
                                return Qt.rgba(root.titleRightEnd.r, root.titleRightEnd.g, root.titleRightEnd.b, modelData.a);
                            }
                            if (modelData.kind === "light") {
                                return Qt.rgba(root.titleLeftEnd.r, root.titleLeftEnd.g, root.titleLeftEnd.b, modelData.a);
                            }
                            if (modelData.kind === "highlight") {
                                return Qt.rgba(root.hanjiHighlight.r, root.hanjiHighlight.g, root.hanjiHighlight.b, modelData.a);
                            }
                            if (modelData.kind === "sophora") {
                                var inlay = decoration.client.active ? root.sophoraInlay : root.gallnutInlay;
                                return Qt.rgba(inlay.r, inlay.g, inlay.b, modelData.a);
                            }
                            return Qt.rgba(root.titleMidTone.r, root.titleMidTone.g, root.titleMidTone.b, modelData.a);
                        }
                    }
                }
            }

            // Smooth vertical Plastique gloss sheen
            Rectangle {
                anchors.fill: parent
                gradient: Gradient {
                    GradientStop { position: 0.0; color: Qt.rgba(root.hanjiHighlight.r, root.hanjiHighlight.g, root.hanjiHighlight.b, 0.14) }
                    GradientStop { position: 0.48; color: Qt.rgba(root.walnutShadow.r, root.walnutShadow.g, root.walnutShadow.b, 0.0) }
                    GradientStop { position: 1.0; color: Qt.rgba(root.walnutShadow.r, root.walnutShadow.g, root.walnutShadow.b, 0.10) }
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
                color: Qt.rgba(root.hanjiHighlight.r, root.hanjiHighlight.g, root.hanjiHighlight.b, decoration.client.maximized ? 0.24 : 0.36)
            }

            // Balanced Craft inlay hairline: 2px Sophora gold (active) / 1px Gallnut (inactive)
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

            // Title text and sculpted Plastique caption button row
            Item {
                id: titleRow
                readonly property real captionHeight: Math.max(root.buttonSize, caption.implicitHeight + 4)
                readonly property int topMargin: decoration.client.maximized ? 1 : 2
                readonly property int bottomMargin: decoration.client.maximized ? 2 : 3
                readonly property real normalHeight: captionHeight + 5
                readonly property real maximizedHeight: captionHeight + 3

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
                    color: Qt.rgba(root.walnutShadow.r, root.walnutShadow.g, root.walnutShadow.b, 0.48)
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
