#!/usr/bin/env python3
"""Generate NaturalDyesLight and NaturalDyesDark KDE Plasma 6.8 Desktop Styles from palette.json.

Each variant produces 23 SVGs across widgets/, dialogs/, solid/, opaque/, translucent/
plus metadata.json (X-Plasma-API: 5.0), plasmarc (AdaptiveTransparency enabled), and colors.

Balanced Craft 6-Dye Accents:
  - Indigo:    active taskbar bar (3px), focused viewitem selection, active meter alt
  - Sappan:    open/inactive taskbar bar (2px)
  - Onion:     hover taskbar bar (2px), button/lineedit hover & focus borders, active bar meter
  - Sophora:   active tab bar (3px), attention taskbar bar (3px), tooltip left accent strip
  - Gallnut:   viewitem hover wash, sunken frame & bar-meter inactive trough
  - Dancheong: progress taskbar bar (3px)

Zero pure white (#FFFFFF), zero pure black (#000000), and zero neutral R==G==B greys in all
visible artwork. Standard invisible Plasma KSvg layout hint rects use #ff00ff/#00ff00/#800080/#ff6600.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import sys
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

ROOT = pathlib.Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette.json"
SCHEME_DIR = ROOT / "color-scheme"
PLASMA_ROOT = ROOT / "plasma-desktoptheme"

# Standard invisible Plasma KSvg layout hint markers
HINT_MARGIN = "#ff00ff"
HINT_INSET = "#00ff00"
HINT_THICK = "#800080"
HINT_FLAG = "#ff6600"


def _color_scheme_css(v: dict) -> str:
    s = v["surfaces"]
    ink = v["ink"]
    d = v["dyes"]
    sem = v["semantic"]
    return "\n".join([
        f".ColorScheme-Text {{ color:{ink['primary']}; }}",
        f".ColorScheme-Background {{ color:{s['window_bg']}; }}",
        f".ColorScheme-Highlight {{ color:{d['indigo']['primary']}; }}",
        f".ColorScheme-ViewText {{ color:{ink['primary']}; }}",
        f".ColorScheme-ViewBackground {{ color:{s['view_bg']}; }}",
        f".ColorScheme-ViewHover {{ color:{d['onion']['hover']}; }}",
        f".ColorScheme-ViewFocus {{ color:{d['onion']['focus']}; }}",
        f".ColorScheme-ButtonText {{ color:{ink['primary']}; }}",
        f".ColorScheme-ButtonBackground {{ color:{s['button_bg']}; }}",
        f".ColorScheme-ButtonHover {{ color:{d['onion']['hover']}; }}",
        f".ColorScheme-ButtonFocus {{ color:{d['onion']['focus']}; }}",
        f".ColorScheme-PositiveText {{ color:{sem['positive']}; }}",
        f".ColorScheme-NeutralText {{ color:{sem['neutral']}; }}",
        f".ColorScheme-NegativeText {{ color:{sem['negative']}; }}",
    ])


def _make_svg(width: int, height: int, css: str) -> ET.Element:
    svg = ET.Element(
        f"{{{SVG_NS}}}svg",
        {"width": str(width), "height": str(height), "viewBox": f"0 0 {width} {height}", "version": "1.1"},
    )
    style = ET.SubElement(svg, f"{{{SVG_NS}}}style", {"id": "current-color-scheme", "type": "text/css"})
    style.text = css
    return svg


def _rect(
    parent: ET.Element,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str,
    *,
    elem_id: str | None = None,
    fill_opacity: float | None = None,
    stroke: str | None = None,
    stroke_width: float | None = None,
) -> ET.Element:
    attrs: dict[str, str] = {"x": f"{x:g}", "y": f"{y:g}", "width": f"{w:g}", "height": f"{h:g}"}
    if elem_id:
        attrs["id"] = elem_id
    style_parts = [f"fill:{fill}"]
    if fill_opacity is not None:
        style_parts.append(f"fill-opacity:{fill_opacity:g}")
    if stroke:
        style_parts.append(f"stroke:{stroke}")
        style_parts.append(f"stroke-width:{(stroke_width if stroke_width is not None else 1):g}")
    else:
        style_parts.append("stroke:none")
    attrs["style"] = ";".join(style_parts)
    return ET.SubElement(parent, f"{{{SVG_NS}}}rect", attrs)


def _path(
    parent: ET.Element,
    d: str,
    fill: str,
    *,
    fill_opacity: float | None = None,
    stroke: str | None = None,
    stroke_width: float | None = None,
    stroke_opacity: float | None = None,
) -> ET.Element:
    style_parts = [f"fill:{fill}"]
    if fill_opacity is not None:
        style_parts.append(f"fill-opacity:{fill_opacity:g}")
    if stroke:
        style_parts.append(f"stroke:{stroke}")
        style_parts.append(f"stroke-width:{(stroke_width if stroke_width is not None else 1):g}")
        if stroke_opacity is not None:
            style_parts.append(f"stroke-opacity:{stroke_opacity:g}")
    else:
        style_parts.append("stroke:none")
    return ET.SubElement(parent, f"{{{SVG_NS}}}path", {"d": d, "style": ";".join(style_parts)})


def _hint(parent: ET.Element, elem_id: str, x: float, y: float, w: float, h: float, color: str) -> None:
    _rect(parent, x, y, w, h, color, elem_id=elem_id)


def _add_bevel_card_9patch(
    parent: ET.Element,
    prefix: str,
    x: int,
    y: int,
    inner_w: int,
    inner_h: int,
    edge: int,
    fill: str,
    border: str,
    tl_bevel: str | None,
    br_bevel: str | None,
    *,
    fill_opacity: float = 1.0,
    border_width: int = 1,
    corner_cut: int = 1,
    bevel_opacity: float = 0.85,
    border_opacity: float = 1.0,
    left_accent: str | None = None,
    left_accent_w: int = 2,
    center_border_override: dict[str, str] | None = None,
) -> None:
    p = f"{prefix}-" if prefix else ""
    rx = x + edge + inner_w
    by = y + edge + inner_h
    bw = border_width
    top_border = (center_border_override or {}).get("top", border)
    bot_border = (center_border_override or {}).get("bottom", border)
    left_border = (center_border_override or {}).get("left", border)
    right_border = (center_border_override or {}).get("right", border)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}center"})
    _rect(g, x + edge, y + edge, inner_w, inner_h, fill, fill_opacity=fill_opacity)

    def _corner_fill(cx: int, cy: int, which: str) -> None:
        if corner_cut <= 0:
            _rect(g, cx, cy, edge, edge, fill, fill_opacity=fill_opacity)
            return
        c = corner_cut
        if which == "tl":
            d = f"M {cx + c},{cy} H {cx + edge} V {cy + edge} H {cx} V {cy + c} Q {cx},{cy} {cx + c},{cy} Z"
        elif which == "tr":
            d = f"M {cx},{cy} H {cx + edge - c} Q {cx + edge},{cy} {cx + edge},{cy + c} V {cy + edge} H {cx} Z"
        elif which == "bl":
            d = f"M {cx},{cy} H {cx + edge} V {cy + edge} H {cx + c} Q {cx},{cy + edge} {cx},{cy + edge - c} Z"
        else:
            d = f"M {cx},{cy} H {cx + edge} V {cy + edge - c} Q {cx + edge},{cy + edge} {cx + edge - c},{cy + edge} H {cx} Z"
        _path(g, d, fill, fill_opacity=fill_opacity)

    def _corner_stroke(cx: int, cy: int, which: str, bcol: str, bevel_col: str | None) -> None:
        if bcol and bw > 0:
            if corner_cut <= 0:
                if which == "tl":
                    _rect(g, cx, cy, edge, bw, bcol, fill_opacity=border_opacity)
                    _rect(g, cx, cy + bw, bw, edge - bw, bcol, fill_opacity=border_opacity)
                elif which == "tr":
                    _rect(g, cx, cy, edge, bw, bcol, fill_opacity=border_opacity)
                    _rect(g, cx + edge - bw, cy + bw, bw, edge - bw, bcol, fill_opacity=border_opacity)
                elif which == "bl":
                    _rect(g, cx, cy, bw, edge - bw, bcol, fill_opacity=border_opacity)
                    _rect(g, cx, cy + edge - bw, edge, bw, bcol, fill_opacity=border_opacity)
                else:
                    _rect(g, cx + edge - bw, cy, bw, edge - bw, bcol, fill_opacity=border_opacity)
                    _rect(g, cx, cy + edge - bw, edge, bw, bcol, fill_opacity=border_opacity)
            else:
                c = corner_cut
                o = bw / 2.0
                if which == "tl":
                    d = f"M {cx + o},{cy + edge} V {cy + c + o} Q {cx + o},{cy + o} {cx + c + o},{cy + o} H {cx + edge}"
                elif which == "tr":
                    d = f"M {cx},{cy + o} H {cx + edge - c - o} Q {cx + edge - o},{cy + o} {cx + edge - o},{cy + c + o} V {cy + edge}"
                elif which == "bl":
                    d = f"M {cx + o},{cy} V {cy + edge - c - o} Q {cx + o},{cy + edge - o} {cx + c + o},{cy + edge - o} H {cx + edge}"
                else:
                    d = f"M {cx + edge - o},{cy} V {cy + edge - c - o} Q {cx + edge - o},{cy + edge - o} {cx + edge - c - o},{cy + edge - o} H {cx}"
                _path(g, d, "none", stroke=bcol, stroke_width=bw, stroke_opacity=border_opacity)

        if bevel_col and edge > bw + 1:
            pad = max(0, corner_cut - 1)
            if which == "tl":
                _rect(g, cx + bw + pad, cy + bw, edge - bw - pad, 1, bevel_col, fill_opacity=bevel_opacity)
                _rect(g, cx + bw, cy + bw + pad, 1, edge - bw - pad, bevel_col, fill_opacity=bevel_opacity)
            elif which == "tr":
                _rect(g, cx, cy + bw, edge - bw - pad, 1, tl_bevel or bevel_col, fill_opacity=bevel_opacity)
                _rect(g, cx + edge - bw - 1, cy + bw + pad, 1, edge - bw - pad, br_bevel or bevel_col, fill_opacity=bevel_opacity)
            elif which == "bl":
                _rect(g, cx + bw, cy, 1, edge - bw - pad, tl_bevel or bevel_col, fill_opacity=bevel_opacity)
                _rect(g, cx + bw + pad, cy + edge - bw - 1, edge - bw - pad, 1, br_bevel or bevel_col, fill_opacity=bevel_opacity)
            else:
                _rect(g, cx + edge - bw - 1, cy, 1, edge - bw - pad, bevel_col, fill_opacity=bevel_opacity)
                _rect(g, cx, cy + edge - bw - 1, edge - bw - pad, 1, bevel_col, fill_opacity=bevel_opacity)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}topleft"})
    _corner_fill(x, y, "tl")
    _corner_stroke(x, y, "tl", top_border, tl_bevel)
    if left_accent:
        _rect(g, x + bw, y + max(2, corner_cut), left_accent_w, edge - max(2, corner_cut), left_accent)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}top"})
    _rect(g, x + edge, y, inner_w, edge, fill, fill_opacity=fill_opacity)
    if top_border and bw > 0:
        _rect(g, x + edge, y, inner_w, bw, top_border, fill_opacity=border_opacity)
    if tl_bevel and edge > bw:
        _rect(g, x + edge, y + bw, inner_w, 1, tl_bevel, fill_opacity=bevel_opacity)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}topright"})
    _corner_fill(rx, y, "tr")
    _corner_stroke(rx, y, "tr", top_border, br_bevel or tl_bevel)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}left"})
    _rect(g, x, y + edge, edge, inner_h, fill, fill_opacity=fill_opacity)
    if left_border and bw > 0:
        _rect(g, x, y + edge, bw, inner_h, left_border, fill_opacity=border_opacity)
    if left_accent:
        _rect(g, x + bw, y + edge, left_accent_w, inner_h, left_accent)
    elif tl_bevel and edge > bw:
        _rect(g, x + bw, y + edge, 1, inner_h, tl_bevel, fill_opacity=bevel_opacity)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}right"})
    _rect(g, rx, y + edge, edge, inner_h, fill, fill_opacity=fill_opacity)
    if right_border and bw > 0:
        _rect(g, rx + edge - bw, y + edge, bw, inner_h, right_border, fill_opacity=border_opacity)
    if br_bevel and edge > bw:
        _rect(g, rx + edge - bw - 1, y + edge, 1, inner_h, br_bevel, fill_opacity=bevel_opacity)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}bottomleft"})
    _corner_fill(x, by, "bl")
    _corner_stroke(x, by, "bl", bot_border, br_bevel or tl_bevel)
    if left_accent:
        _rect(g, x + bw, by, left_accent_w, edge - max(2, corner_cut), left_accent)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}bottom"})
    _rect(g, x + edge, by, inner_w, edge, fill, fill_opacity=fill_opacity)
    if bot_border and bw > 0:
        _rect(g, x + edge, by + edge - bw, inner_w, bw, bot_border, fill_opacity=border_opacity)
    if br_bevel and edge > bw:
        _rect(g, x + edge, by + edge - bw - 1, inner_w, 1, br_bevel, fill_opacity=bevel_opacity)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{p}bottomright"})
    _corner_fill(rx, by, "br")
    _corner_stroke(rx, by, "br", bot_border, br_bevel)


def _add_shadow_9patch(
    parent: ET.Element,
    x: int,
    y: int,
    inner_w: int,
    inner_h: int,
    shadow_ink: str,
    *,
    spread: int = 10,
    radius: int = 4,
    alpha_scale: float = 1.0,
    with_inset_hints: bool = True,
) -> None:
    rx = x + spread + inner_w
    by = y + spread + inner_h
    bands = [(0, 0.025 * alpha_scale), (2, 0.035 * alpha_scale), (4, 0.045 * alpha_scale), (6, 0.055 * alpha_scale), (8, 0.070 * alpha_scale)]

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-center"})
    _rect(g, x + spread, y + spread, inner_w, inner_h, shadow_ink, fill_opacity=0)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-top"})
    for off, alpha in bands:
        _rect(g, x + spread, y + off, inner_w, spread - off, shadow_ink, fill_opacity=alpha)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-bottom"})
    for off, alpha in bands:
        _rect(g, x + spread, by, inner_w, spread - off, shadow_ink, fill_opacity=alpha * 1.15)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-left"})
    for off, alpha in bands:
        _rect(g, x + off, y + spread, spread - off, inner_h, shadow_ink, fill_opacity=alpha)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": "shadow-right"})
    for off, alpha in bands:
        _rect(g, rx, y + spread, spread - off, inner_h, shadow_ink, fill_opacity=alpha)

    for cname, cx, cy, sx, sy in [
        ("shadow-topleft", x, y, x + spread, y + spread),
        ("shadow-topright", rx, y, rx, y + spread),
        ("shadow-bottomleft", x, by, x + spread, by),
        ("shadow-bottomright", rx, by, rx, by),
    ]:
        g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": cname})
        _rect(g, cx, cy, spread, spread, shadow_ink, fill_opacity=0)
        for off, alpha in bands:
            r = max(1, radius + spread - off)
            if cname == "shadow-topleft":
                d = f"M {sx},{sy - r} A {r},{r} 0 0 0 {sx - r},{sy} L {sx},{sy} Z"
            elif cname == "shadow-topright":
                d = f"M {sx},{sy - r} A {r},{r} 0 0 1 {sx + r},{sy} L {sx},{sy} Z"
            elif cname == "shadow-bottomleft":
                d = f"M {sx - r},{sy} A {r},{r} 0 0 0 {sx},{sy + r} L {sx},{sy} Z"
            else:
                d = f"M {sx + r},{sy} A {r},{r} 0 0 1 {sx},{sy + r} L {sx},{sy} Z"
            _path(g, d, shadow_ink, fill_opacity=alpha * (1.15 if "bottom" in cname else 1.0))

    mid_x = x + spread + inner_w // 2 - 1
    mid_y = y + spread + inner_h // 2 - 1
    _hint(parent, "shadow-hint-top-margin", mid_x, y, 2, spread, HINT_MARGIN)
    _hint(parent, "shadow-hint-bottom-margin", mid_x, by, 2, spread, HINT_MARGIN)
    _hint(parent, "shadow-hint-left-margin", x, mid_y, spread, 2, HINT_MARGIN)
    _hint(parent, "shadow-hint-right-margin", rx, mid_y, spread, 2, HINT_MARGIN)
    if with_inset_hints:
        _hint(parent, "shadow-hint-top-inset", mid_x + 4, y, 2, spread, HINT_INSET)
        _hint(parent, "shadow-hint-bottom-inset", mid_x + 4, by, 2, spread, HINT_INSET)
        _hint(parent, "shadow-hint-left-inset", x, mid_y + 4, spread, 2, HINT_INSET)
        _hint(parent, "shadow-hint-right-inset", rx, mid_y + 4, spread, 2, HINT_INSET)


def _add_task_edge_bar(parent: ET.Element, prefix: str, x: int, y: int, inner_w: int, inner_h: int, edge: int, orient: str, color: str, thickness: int) -> None:
    rx = x + edge + inner_w
    by = y + edge + inner_h

    def find_g(part: str) -> ET.Element:
        target = f"{prefix}-{part}"
        for elem in parent:
            if elem.attrib.get("id") == target:
                return elem
        raise ValueError(f"Missing slice {target}")

    if orient == "":
        _rect(find_g("bottom"), x + edge, by + edge - thickness, inner_w, thickness, color)
        _rect(find_g("bottomleft"), x + 1, by + edge - thickness, edge - 1, thickness, color)
        _rect(find_g("bottomright"), rx, by + edge - thickness, edge - 1, thickness, color)
    elif orient == "north-":
        _rect(find_g("top"), x + edge, y, inner_w, thickness, color)
        _rect(find_g("topleft"), x + 1, y, edge - 1, thickness, color)
        _rect(find_g("topright"), rx, y, edge - 1, thickness, color)
    elif orient == "west-":
        _rect(find_g("left"), x, y + edge, thickness, inner_h, color)
        _rect(find_g("topleft"), x, y + 1, thickness, edge - 1, color)
        _rect(find_g("bottomleft"), x, by, thickness, edge - 1, color)
    elif orient == "east-":
        _rect(find_g("right"), rx + edge - thickness, y + edge, thickness, inner_h, color)
        _rect(find_g("topright"), rx + edge - thickness, y + 1, thickness, edge - 1, color)
        _rect(find_g("bottomright"), rx + edge - thickness, by, thickness, edge - 1, color)


def _write_svg(out_dir: pathlib.Path, rel_path: str, variant_name: str, svg: ET.Element) -> None:
    out = out_dir / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    xml = ET.tostring(svg, encoding="unicode")
    out.write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f"<!-- Generated by scripts/build_plasma_theme.py for {variant_name} Plasma 6.8 -->\n"
        f"{xml}\n",
        encoding="utf-8",
    )


def build_variant(v: dict, is_dark: bool) -> None:
    out_dir = PLASMA_ROOT / v["id"]
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    s = v["surfaces"]
    ink = v["ink"]
    d = v["dyes"]
    css = _color_scheme_css(v)
    alpha_scale = 1.45 if is_dark else 1.0

    # Metadata & configs
    metadata = f"""{{
    "KPlugin": {{
        "Authors": [
            {{
                "Name": "Natural Dyes Theme"
            }}
        ],
        "Description": "{v['name']} ({v['subtitle']}) — Smooth Plastique 3D panels with Balanced Craft 6-dye accents for KDE Plasma 6",
        "EnabledByDefault": true,
        "Id": "{v['id']}",
        "License": "GPL-2.0-or-later",
        "Name": "{v['name']}",
        "Version": "0.1.0"
    }},
    "X-Plasma-API": "5.0"
}}
"""
    (out_dir / "metadata.json").write_text(metadata, encoding="utf-8")

    plasmarc = f"""[Wallpaper]
defaultWallpaperTheme={v['id']}
defaultFileSuffix=.png
defaultWidth=3840
defaultHeight=2160

[AdaptiveTransparency]
enabled=true

[ContrastEffect]
enabled=false
"""
    (out_dir / "plasmarc").write_text(plasmarc, encoding="utf-8")
    shutil.copyfile(SCHEME_DIR / f"{v['id']}.colors", out_dir / "colors")

    def surface_card(
        rel_path: str,
        fill: str,
        border: str,
        tl_bevel: str,
        br_bevel: str | None,
        *,
        fill_opacity: float = 1.0,
        corner_cut: int = 3,
        margin: int = 4,
        include_thick: bool = False,
        left_accent: str | None = None,
    ) -> None:
        edge, inner = 6, 32
        svg = _make_svg(200, 120, css)
        _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
        cx, cy = 10, 10
        _add_bevel_card_9patch(
            svg, "", cx, cy, inner, inner, edge, fill, border, tl_bevel, br_bevel,
            fill_opacity=fill_opacity, border_width=1, corner_cut=corner_cut, left_accent=left_accent,
        )
        mid_x, mid_y = cx + edge + inner // 2 - 2, cy + edge + inner // 2 - 2
        _hint(svg, "hint-top-margin", mid_x, cy, 4, margin, HINT_MARGIN)
        _hint(svg, "hint-bottom-margin", mid_x, cy + 2 * edge + inner - margin, 4, margin, HINT_MARGIN)
        _hint(svg, "hint-left-margin", cx, mid_y, margin + (2 if left_accent else 0), 4, HINT_MARGIN)
        _hint(svg, "hint-right-margin", cx + 2 * edge + inner - margin, mid_y, margin, 4, HINT_MARGIN)
        if include_thick:
            _rect(svg, 10, 68, 12, 12, fill, elem_id="thick-center", fill_opacity=0)
            _hint(svg, "thick-hint-top-margin", 34, 68, 4, 8, HINT_THICK)
            _hint(svg, "thick-hint-bottom-margin", 34, 96, 4, 8, HINT_THICK)
            _hint(svg, "thick-hint-left-margin", 24, 82, 8, 4, HINT_THICK)
            _hint(svg, "thick-hint-right-margin", 44, 82, 8, 4, HINT_THICK)
        _add_shadow_9patch(svg, 70, 6, inner, inner, ink["shadow"], spread=10, radius=corner_cut, alpha_scale=alpha_scale)
        _add_bevel_card_9patch(svg, "mask", 140, 10, inner, inner, edge, ink["primary"], "", None, None, border_width=0, corner_cut=corner_cut)
        _write_svg(out_dir, rel_path, v["name"], svg)

    # Panel backgrounds (4)
    for rel, alpha in [
        ("widgets/panel-background.svg", 1.0),
        ("solid/widgets/panel-background.svg", 1.0),
        ("opaque/widgets/panel-background.svg", 1.0),
        ("translucent/widgets/panel-background.svg", 0.92),
    ]:
        surface_card(rel, s["window_bg"], s["border_dark"] if is_dark else s["border_mid"], s["border_light"], s["border_dark"], fill_opacity=alpha, corner_cut=3, margin=4, include_thick=True)

    # Dialogs / Popups (2)
    for rel, alpha in [("dialogs/background.svg", 0.96), ("opaque/dialogs/background.svg", 1.0)]:
        surface_card(rel, s["header_bg"], s["border_dark"], s["border_light"], s["window_alt"], fill_opacity=alpha, corner_cut=4, margin=4)

    # Desktop widget cards (3)
    for rel, alpha in [
        ("widgets/background.svg", 1.0),
        ("solid/widgets/background.svg", 1.0),
        ("translucent/widgets/background.svg", 0.90),
    ]:
        surface_card(rel, s["window_bg"], s["border_mid"], s["border_light"], s["window_alt"], fill_opacity=alpha, corner_cut=3, margin=6)

    # Tooltips with Sophora gold left accent strip (4)
    for rel, alpha in [
        ("widgets/tooltip.svg", 1.0),
        ("solid/widgets/tooltip.svg", 1.0),
        ("opaque/widgets/tooltip.svg", 1.0),
        ("translucent/widgets/tooltip.svg", 0.96),
    ]:
        surface_card(rel, s["tooltip_bg"], s["border_dark"] if is_dark else s["border_mid"], s["border_light"], s["border_mid"], fill_opacity=alpha, corner_cut=3, margin=6, left_accent=d["sophora"]["primary"])

    # Plasmoid heading (1)
    svg = _make_svg(120, 60, css)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
    _add_bevel_card_9patch(svg, "header", 10, 10, 28, 20, 6, s["header_bg"], "", s["border_light"], None, corner_cut=0, center_border_override={"top": "", "left": "", "right": "", "bottom": s["border_mid"]})
    _add_bevel_card_9patch(svg, "footer", 64, 10, 28, 20, 6, s["window_alt"], "", None, None, corner_cut=0, center_border_override={"top": s["border_mid"], "left": "", "right": "", "bottom": ""})
    _hint(svg, "hint-top-margin", 28, 10, 4, 6, HINT_MARGIN)
    _hint(svg, "hint-bottom-margin", 28, 36, 4, 6, HINT_MARGIN)
    _hint(svg, "hint-left-margin", 10, 24, 6, 4, HINT_MARGIN)
    _hint(svg, "hint-right-margin", 44, 24, 6, 4, HINT_MARGIN)
    _write_svg(out_dir, "widgets/plasmoidheading.svg", v["name"], svg)

    # Tasks (6 Balanced Craft states x 4 orientations) (1)
    task_states = [
        ("normal", s["button_bg"], 1.0, s["border_mid"], s["border_light"], s["button_bottom"], d["sappan"]["primary"], 2),
        ("focus", s["gallnut_wash_top"] if False else (d["indigo"]["soft"] if not is_dark else d["indigo"]["soft"]), 1.0, d["indigo"]["primary"], s["border_light"], d["indigo"]["dark"], d["indigo"]["primary"], 3),
        ("hover", s["gallnut_wash_top"], 1.0, d["onion"]["hover"], s["border_light"], s["gallnut_wash_bot"], d["onion"]["hover"], 2),
        ("attention", "#f4e4ce" if not is_dark else "#4d3e24", 1.0, d["sophora"]["primary"], s["border_light"], d["sophora"]["deep"], d["sophora"]["primary"], 3),
        ("minimized", s["window_alt"], 0.78, s["border_mid"], None, None, None, 0),
        ("progress", "#d4e6de" if not is_dark else "#27473b", 1.0, d["dancheong"]["primary"], s["border_light"], d["dancheong"]["dark"], d["dancheong"]["primary"], 3),
    ]
    edge, iw, ih, cstep, rstep = 4, 28, 20, 48, 40
    svg = _make_svg(16 + len(task_states) * cstep, 20 + 4 * rstep, css)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
    for r_idx, orient in enumerate(["", "north-", "west-", "east-"]):
        for c_idx, (st_name, fill, fo, border, tl_b, br_b, bar_col, bar_th) in enumerate(task_states):
            prefix = f"{orient}{st_name}"
            x, y = 12 + c_idx * cstep, 14 + r_idx * rstep
            _add_bevel_card_9patch(svg, prefix, x, y, iw, ih, edge, fill, border, tl_b, br_b, fill_opacity=fo, border_width=1, corner_cut=2)
            if bar_col and bar_th > 0:
                _add_task_edge_bar(svg, prefix, x, y, iw, ih, edge, orient, bar_col, bar_th)
    _hint(svg, "normal-hint-top-margin", 28, 14, 4, 4, HINT_MARGIN)
    _hint(svg, "normal-hint-bottom-margin", 28, 14 + ih + 2 * edge - 4, 4, 4, HINT_MARGIN)
    _hint(svg, "normal-hint-left-margin", 12, 26, 4, 4, HINT_MARGIN)
    _hint(svg, "normal-hint-right-margin", 12 + iw + 2 * edge - 4, 26, 4, 4, HINT_MARGIN)
    _write_svg(out_dir, "widgets/tasks.svg", v["name"], svg)

    # Button (Plastique 3D + Onion hover/focus) (1)
    btn_specs = [
        ("normal", s["button_bg"], s["border_dark"], s["border_light"], s["button_bottom"], 1, 6),
        ("hover", s["button_top"], d["onion"]["hover"], s["border_light"], s["button_bg"], 1, 6),
        ("focus", s["button_top"], d["onion"]["focus"], s["border_light"], s["button_bg"], 2, 6),
        ("pressed", s["button_bottom"], s["border_dark"], s["border_dark"] if is_dark else s["window_alt"], s["border_light"], 1, 6),
        ("toolbutton-hover", s["gallnut_wash_top"], d["onion"]["hover"], s["border_light"], s["gallnut_wash_bot"], 1, 4),
        ("toolbutton-focus", s["gallnut_wash_top"], d["onion"]["focus"], s["border_light"], s["gallnut_wash_bot"], 2, 4),
        ("toolbutton-pressed", s["gallnut_wash_bot"], d["indigo"]["primary"], d["indigo"]["dark"], s["border_light"], 1, 4),
    ]
    edge, iw, ih = 6, 28, 22
    svg = _make_svg(360, 120, css)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
    for idx, (prefix, fill, border, tl_b, br_b, bw, margin) in enumerate(btn_specs):
        x, y = 12 + (idx % 4) * 58, 12 + (idx // 4) * 50
        _add_bevel_card_9patch(svg, prefix, x, y, iw, ih, edge, fill, border, tl_b, br_b, border_width=bw, corner_cut=2)
        _hint(svg, f"{prefix}-hint-top-margin", x + 18, y, 4, margin, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-bottom-margin", x + 18, y + ih + 2 * edge - margin, 4, margin, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-left-margin", x, y + 15, margin, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-right-margin", x + iw + 2 * edge - margin, y + 15, margin, 4, HINT_MARGIN)
    _add_shadow_9patch(svg, 250, 10, iw, ih, ink["shadow"], spread=4, radius=2, alpha_scale=alpha_scale, with_inset_hints=False)
    _add_bevel_card_9patch(svg, "mask-normal", 250, 62, iw, ih, edge, ink["primary"], "", None, None, border_width=0, corner_cut=2)
    _write_svg(out_dir, "widgets/button.svg", v["name"], svg)

    # ViewItem (Gallnut hover wash, Indigo selected) (1)
    vi_specs = [
        ("normal", s["window_bg"], 0.0, "", 0.0, None, None),
        ("hover", s["gallnut_wash_top"], 1.0, s["gallnut_wash_border"], 1.0, s["border_light"], None),
        ("selected", d["indigo"]["soft"], 1.0, d["indigo"]["primary"], 1.0, s["border_light"], d["indigo"]["blend"]),
        ("selected+hover", d["indigo"]["primary"], 0.88, d["indigo"]["dark"], 1.0, d["indigo"]["blend"], d["indigo"]["dark"]),
    ]
    edge, iw, ih = 4, 28, 20
    svg = _make_svg(210, 50, css)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
    for idx, (prefix, fill, fo, border, bo, tl_b, br_b) in enumerate(vi_specs):
        _add_bevel_card_9patch(svg, prefix, 10 + idx * 48, 10, iw, ih, edge, fill, border, tl_b, br_b, fill_opacity=fo, border_opacity=bo, border_width=1 if border else 0, corner_cut=2)
    _write_svg(out_dir, "widgets/viewitem.svg", v["name"], svg)

    # Tabbar (3px Sophora Gold active bar!) (1)
    svg = _make_svg(220, 56, css)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
    for idx, (prefix, orient) in enumerate([("north-active-tab", "north-"), ("south-active-tab", ""), ("west-active-tab", "west-"), ("east-active-tab", "east-")]):
        x, y = 10 + idx * 50, 12
        _add_bevel_card_9patch(svg, prefix, x, y, 28, 20, 4, s["gallnut_wash_top"], s["border_mid"], s["border_light"], None, fill_opacity=0.65, corner_cut=2)
        _add_task_edge_bar(svg, prefix, x, y, 28, 20, 4, orient, d["sophora"]["primary"], 3)
        _hint(svg, f"{prefix}-hint-top-margin", x + 16, y, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-bottom-margin", x + 16, y + 24, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-left-margin", x, y + 12, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-right-margin", x + 32, y + 12, 4, 4, HINT_MARGIN)
    _write_svg(out_dir, "widgets/tabbar.svg", v["name"], svg)

    # Frame (plain, raised, sunken Gallnut trough) (1)
    svg = _make_svg(170, 56, css)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
    for idx, (prefix, fill, border, tl_b, br_b) in enumerate([
        ("plain", s["window_bg"], s["border_mid"], None, None),
        ("raised", s["header_bg"], s["border_dark"] if is_dark else s["border_mid"], s["border_light"], s["window_alt"]),
        ("sunken", s["gallnut_trough"], s["border_dark"] if is_dark else s["gallnut_wash_border"], s["border_dark"] if is_dark else s["border_mid"], s["border_light"]),
    ]):
        x, y = 10 + idx * 50, 12
        _add_bevel_card_9patch(svg, prefix, x, y, 28, 22, 4, fill, border, tl_b, br_b, corner_cut=2)
        _hint(svg, f"{prefix}-hint-top-margin", x + 16, y, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-bottom-margin", x + 16, y + 26, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-left-margin", x, y + 13, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-right-margin", x + 32, y + 13, 4, 4, HINT_MARGIN)
    _write_svg(out_dir, "widgets/frame.svg", v["name"], svg)

    # LineEdit (5px horizontal margin, Onion Skin hover/focus) (1)
    svg = _make_svg(230, 56, css)
    _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
    for idx, (prefix, border, tl_b, bw) in enumerate([
        ("base", s["border_dark"], s["gallnut_trough"], 1),
        ("hover", d["onion"]["hover"], s["gallnut_trough"], 1),
        ("focus", d["onion"]["focus"], s["gallnut_wash_top"], 2),
        ("focusframe", d["onion"]["focus"], s["gallnut_wash_top"], 2),
    ]):
        x, y = 10 + idx * 52, 12
        _add_bevel_card_9patch(svg, prefix, x, y, 28, 18, 5, s["view_bg"], border, tl_b, s["border_light"], border_width=bw, corner_cut=2)
        _hint(svg, f"{prefix}-hint-top-margin", x + 17, y, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-bottom-margin", x + 17, y + 24, 4, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-left-margin", x, y + 12, 5, 4, HINT_MARGIN)
        _hint(svg, f"{prefix}-hint-right-margin", x + 33, y + 12, 5, 4, HINT_MARGIN)
    _write_svg(out_dir, "widgets/lineedit.svg", v["name"], svg)

    # Bar meters (horizontal & vertical: Gallnut trough -> Onion Skin active) (2)
    for rel, vertical in [("widgets/bar_meter_horizontal.svg", False), ("widgets/bar_meter_vertical.svg", True)]:
        iw, ih = (6, 28) if vertical else (28, 6)
        svg = _make_svg(110, 64, css)
        _hint(svg, "hint-stretch-borders", 0, 0, 4, 4, HINT_FLAG)
        _hint(svg, "hint-bar-size", 0, 6, 8, 8, HINT_FLAG)
        _add_bevel_card_9patch(svg, "bar-inactive", 16, 12, iw, ih, 3, s["gallnut_trough"], s["border_dark"] if is_dark else s["gallnut_wash_border"], s["border_dark"] if is_dark else s["border_mid"], s["border_light"], corner_cut=1)
        ax, ay = (46, 12) if vertical else (16, 36)
        _add_bevel_card_9patch(svg, "bar-active", ax, ay, iw, ih, 3, d["onion"]["primary"], d["onion"]["dark"], d["sophora"]["bright"], None, corner_cut=1)
        _write_svg(out_dir, rel, v["name"], svg)

    # Slider knobs (Onion Skin hover & focus rings) (1)
    svg = _make_svg(160, 80, css)
    _hint(svg, "hint-handle-size", 0, 0, 20, 20, HINT_FLAG)

    def add_knob(eid: str, cx: int, cy: int, border: str, ring: str, core: str, shadow_only: bool = False) -> None:
        g = ET.SubElement(svg, f"{{{SVG_NS}}}g", {"id": eid})
        _rect(g, cx - 10, cy - 10, 20, 20, s["window_bg"], fill_opacity=0)
        if shadow_only:
            ET.SubElement(g, f"{{{SVG_NS}}}circle", {"cx": str(cx), "cy": str(cy + 1), "r": "8", "style": f"fill:{ink['shadow']};fill-opacity:0.28;stroke:none"})
            return
        ET.SubElement(g, f"{{{SVG_NS}}}circle", {"cx": str(cx), "cy": str(cy), "r": "8", "style": f"fill:{core};stroke:{border};stroke-width:1.25"})
        ET.SubElement(g, f"{{{SVG_NS}}}circle", {"cx": str(cx), "cy": str(cy), "r": "6.5", "style": f"fill:none;stroke:{ring};stroke-width:1"})
        ET.SubElement(g, f"{{{SVG_NS}}}circle", {"cx": str(cx), "cy": str(cy), "r": "2.2", "style": f"fill:{border};fill-opacity:0.75;stroke:none"})

    for row, orient in enumerate(("horizontal", "vertical")):
        cy = 22 + row * 36
        add_knob(f"{orient}-slider-handle", 34, cy, s["border_dark"], s["border_light"], s["button_bg"])
        add_knob(f"{orient}-slider-hover", 66, cy, d["onion"]["hover"], d["sophora"]["bright"], s["button_top"])
        add_knob(f"{orient}-slider-focus", 98, cy, d["indigo"]["dark"], d["onion"]["bright"], d["indigo"]["soft"])
        add_knob(f"{orient}-slider-shadow", 130, cy, s["border_dark"], s["border_light"], s["button_bg"], shadow_only=True)
    _write_svg(out_dir, "widgets/slider.svg", v["name"], svg)

    svgs = sorted(out_dir.rglob("*.svg"))
    print(f"Built Plasma Desktop Style {v['id']} -> {out_dir} ({len(svgs)} SVGs + metadata.json, plasmarc, colors)")


def main() -> int:
    palette = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    build_variant(palette["light"], is_dark=False)
    build_variant(palette["dark"], is_dark=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
