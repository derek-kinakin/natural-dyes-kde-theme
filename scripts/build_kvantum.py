#!/usr/bin/env python3
"""Generate NaturalDyesLight and NaturalDyesDark Kvantum 1.1.6 themes from palette.json.

- NaturalDyesLight: derived from /usr/share/Kvantum/KvOxygen (Hanok Granite & Hanji)
- NaturalDyesDark:  derived from /usr/share/Kvantum/KvDark   (Hanok Walnut)

Both apply Washi Watercolor's Qt Plastique geometry (16px non-overlay arrow scrollbars
with 3x3 grip dots, 5px horizontal input padding, attached active tabs, 14px progress bars,
21-element warm tooltips with Sophora gold left accent) and the Balanced Craft 6-dye roles.
Zero pure white (#FFFFFF), zero pure black (#000000), and zero neutral R==G==B greys
in all visible artwork (only Kvantum's invisible #b74aff shadow hint marker is preserved).
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)

ROOT = pathlib.Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette.json"
SRC_LIGHT_SVG = pathlib.Path("/usr/share/Kvantum/KvOxygen/KvOxygen.svg")
SRC_LIGHT_KV = pathlib.Path("/usr/share/Kvantum/KvOxygen/KvOxygen.kvconfig")
SRC_DARK_SVG = pathlib.Path("/usr/share/Kvantum/KvDark/KvDark.svg")
SRC_DARK_KV = pathlib.Path("/usr/share/Kvantum/KvDark/KvDark.kvconfig")

PROTECTED_HEX = {"#b74aff"}

# Complete hex6/hex3 maps for KvOxygen.svg -> Hanok Granite & Hanji (Light)
LIGHT_HEX6_MAP = {
    "#fafafa": "#f5f1e8",
    "#eceaea": "#efeae0",
    "#ebebeb": "#ece7dc",
    "#eae8e7": "#e4dfd5",
    "#e8e5e4": "#e2dcd1",
    "#dedbda": "#ddd7cb",
    "#dad6d4": "#d8d2c6",
    "#d2d2d2": "#d2cbbf",
    "#ccc7c4": "#ccc5b8",
    "#cac5c1": "#c7bfb2",
    "#bebebe": "#bdb6a9",
    "#beb8b4": "#b8b0a3",
    "#bdb7b5": "#b3aba0",
    "#b7b4b1": "#ada498",
    "#b4b4b4": "#a89f93",
    "#b3b3b5": "#a59c90",
    "#a8a4a2": "#9d9488",
    "#a0a0a0": "#968d81",
    "#9e948e": "#91887c",
    "#9d9d9d": "#8e8579",
    "#969696": "#867e73",
    "#918b87": "#81796e",
    "#7e7e7e": "#746c62",
    "#7b7b7b": "#6d655c",
    "#6e6e6e": "#625a52",
    "#5a5a5a": "#534c45",
    "#505050": "#48423c",
    "#464646": "#3f3934",
    "#3c3c3c": "#36302b",
    "#373737": "#302b26",
    "#141414": "#26211d",
    "#040404": "#211c18",
    # Oxygen blues -> Indigo
    "#749fcc": "#5986a1",
    "#639bd7": "#3e6e8a",
    "#3880cc": "#35637d",
    "#3176bf": "#2c5770",
    "#2d6caf": "#254c63",
    "#356393": "#22465b",
    "#0078f0": "#3a6984",
    "#005ab4": "#1e4054",
    # Oxygen red -> Sappan
    "#bf3131": "#9e2326",
}

LIGHT_HEX3_MAP = {
    "#fff": "#f6f2e9",
    "#000": "#211c18",
    "#aaa": "#a89f93",
}

# Complete hex6/hex3 maps for KvDark.svg -> Hanok Walnut (Dark)
DARK_HEX6_MAP = {
    "#0a0a0a": "#181411",
    "#141414": "#1d1916",
    "#191919": "#211d19",
    "#1a1a1a": "#231f1c",
    "#1e1e1e": "#27221e",
    "#232323": "#2a2521",
    "#242424": "#2d2824",
    "#282828": "#312c27",
    "#323232": "#36312c",
    "#373737": "#39332e",
    "#3c3c3c": "#3b3530",
    "#4d4d4d": "#48413a",
    "#585858": "#504840",
    "#5a5a5a": "#524a42",
    "#5e5e5e": "#554d45",
    "#616161": "#585047",
    "#646464": "#5c544b",
    "#757575": "#6b6258",
    "#787878": "#6f665c",
    "#808080": "#776e63",
    "#828282": "#7a7166",
    "#858585": "#7d7469",
    "#969696": "#8d8478",
    "#9c9696": "#948a7e",
    "#a0a0a0": "#968d81",
    "#a3a3a3": "#9a9185",
    "#a6a6a6": "#9e9589",
    "#a8a8a8": "#a1988c",
    "#b2b2b2": "#aca396",
    "#b4b4b4": "#b0a79a",
    "#bebebe": "#bbb2a4",
    "#bfbfbf": "#bdb4a6",
    "#c2bcbc": "#c1b8aa",
    "#c8c8c8": "#c6bdb0",
    "#d2d2d2": "#d1c8bb",
    "#d4d4d4": "#d4cbc0",
    "#dedede": "#dfd7cb",
    "#e3e3e3": "#e5ded2",
    "#f2f2f2": "#f2ece0",
}

DARK_HEX3_MAP = {
    "#000": "#181411",
    "#555": "#4d453d",
    "#aaa": "#9e9589",
    "#ccc": "#c6bdb0",
    "#fff": "#f2ece0",
}

GENERAL_OVERRIDES_BASE = {
    "scroll_width": "16",
    "scroll_min_extent": "48",
    "scroll_arrows": "true",
    "transient_scrollbar": "false",
    "transient_groove": "false",
    "attach_active_tab": "true",
    "joined_inactive_tabs": "true",
    "progressbar_thickness": "14",
    "spread_progressbar": "false",
    "textless_progressbar": "false",
    "menu_shadow_depth": "7",
    "tooltip_shadow_depth": "6",
    "merge_menubar_with_toolbar": "false",
    "groupbox_top_label": "true",
    "square_combo_button": "true",
    "animate_states": "true",
    "respect_DE": "true",
}


def _svg_rect(parent: ET.Element, x: float, y: float, w: float, h: float, fill: str, extra: str = "") -> None:
    style = f"fill:{fill}" + (f";{extra}" if extra else "")
    ET.SubElement(
        parent,
        f"{{{SVG_NS}}}rect",
        {"x": f"{x:g}", "y": f"{y:g}", "width": f"{w:g}", "height": f"{h:g}", "style": style},
    )


def _svg_path(parent: ET.Element, d: str, style: str) -> None:
    ET.SubElement(parent, f"{{{SVG_NS}}}path", {"d": d, "style": style})


def _replace_style_prop(style: str, prop: str, value: str) -> str:
    pat = re.compile(rf"(^|;)\s*{re.escape(prop)}\s*:[^;]*")
    if pat.search(style):
        return pat.sub(rf"\1{prop}:{value}", style)
    return (style + ";" if style and not style.endswith(";") else style) + f"{prop}:{value}"


def _set_fill_recursive(elem: ET.Element, fill_val: str, *, skip_none: bool = True, stroke_val: str | None = None) -> None:
    for node in elem.iter():
        tag = node.tag.split("}")[-1]
        if tag in {"path", "rect", "circle", "ellipse", "polygon"}:
            st = node.attrib.get("style", "")
            if skip_none and re.search(r"fill\s*:\s*none", st, re.I):
                pass
            elif "fill-opacity:0" in st.replace(" ", ""):
                pass
            else:
                node.attrib["style"] = _replace_style_prop(st, "fill", fill_val)
            if stroke_val is not None and re.search(r"stroke\s*:\s*(?!none)", st, re.I):
                node.attrib["style"] = _replace_style_prop(node.attrib["style"], "stroke", stroke_val)


def _add_lin_grad_stops(defs: ET.Element, gid: str, stops: list[tuple[str, str]], vertical: bool = False) -> None:
    existing = defs.find(f".//*[@id='{gid}']")
    if existing is not None:
        defs.remove(existing)
    attrs = {"id": gid}
    if vertical:
        attrs.update({"x1": "0", "y1": "0", "x2": "0", "y2": "1"})
    else:
        attrs.update({"x1": "0", "y1": "0", "x2": "1", "y2": "0"})
    lg = ET.SubElement(defs, f"{{{SVG_NS}}}linearGradient", attrs)
    for offset, color in stops:
        ET.SubElement(lg, f"{{{SVG_NS}}}stop", {"offset": offset, "style": f"stop-color:{color}"})


def _add_groove_9patch(
    parent: ET.Element,
    prefix: str,
    x: int,
    y: int,
    *,
    interior: str,
    outer: str,
    shadow: str,
    rim: str,
    inner: int = 24,
) -> None:
    f = 3
    rx = x + f + inner
    by = y + f + inner

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": prefix})
    _svg_rect(g, x + f, y + f, inner, inner, interior)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-topleft"})
    _svg_rect(g, x, y, f, f, interior)
    _svg_rect(g, x, y, f, 1, outer)
    _svg_rect(g, x, y, 1, f, outer)
    _svg_rect(g, x + 1, y + 1, 2, 1, shadow)
    _svg_rect(g, x + 1, y + 2, 1, 1, shadow)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-top"})
    _svg_rect(g, x + f, y, inner, 1, outer)
    _svg_rect(g, x + f, y + 1, inner, 1, shadow)
    _svg_rect(g, x + f, y + 2, inner, 1, interior)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-topright"})
    _svg_rect(g, rx, y, f, f, interior)
    _svg_rect(g, rx, y, f, 1, outer)
    _svg_rect(g, rx + 2, y, 1, f, outer)
    _svg_rect(g, rx, y + 1, 2, 1, shadow)
    _svg_rect(g, rx + 1, y + 2, 1, 1, rim)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-left"})
    _svg_rect(g, x, y + f, 1, inner, outer)
    _svg_rect(g, x + 1, y + f, 1, inner, shadow)
    _svg_rect(g, x + 2, y + f, 1, inner, interior)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-right"})
    _svg_rect(g, rx, y + f, 1, inner, interior)
    _svg_rect(g, rx + 1, y + f, 1, inner, rim)
    _svg_rect(g, rx + 2, y + f, 1, inner, outer)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottomleft"})
    _svg_rect(g, x, by, f, f, interior)
    _svg_rect(g, x, by, 1, f, outer)
    _svg_rect(g, x, by + 2, f, 1, outer)
    _svg_rect(g, x + 1, by, 1, 1, shadow)
    _svg_rect(g, x + 1, by + 1, 2, 1, rim)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottom"})
    _svg_rect(g, x + f, by, inner, 1, interior)
    _svg_rect(g, x + f, by + 1, inner, 1, rim)
    _svg_rect(g, x + f, by + 2, inner, 1, outer)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottomright"})
    _svg_rect(g, rx, by, f, f, interior)
    _svg_rect(g, rx, by + 2, f, 1, outer)
    _svg_rect(g, rx + 2, by, 1, f, outer)
    _svg_rect(g, rx + 1, by, 1, 2, rim)
    _svg_rect(g, rx, by + 1, 1, 1, rim)


def _add_slider_9patch(
    parent: ET.Element,
    prefix: str,
    x: int,
    y: int,
    *,
    interior: str,
    border: str,
    tl_bevel: str,
    br_bevel: str,
    corner: str,
    inner: int = 24,
) -> None:
    f = 4
    rx = x + f + inner
    by = y + f + inner

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": prefix})
    _svg_rect(g, x + f, y + f, inner, inner, interior)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-topleft"})
    _svg_rect(g, x, y, f, f, interior)
    _svg_rect(g, x, y, f, 1, border)
    _svg_rect(g, x, y, 1, f, border)
    _svg_rect(g, x, y, 1, 1, corner)
    _svg_rect(g, x + 1, y + 1, 3, 1, tl_bevel)
    _svg_rect(g, x + 1, y + 2, 1, 2, tl_bevel)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-top"})
    _svg_rect(g, x + f, y, inner, 1, border)
    _svg_rect(g, x + f, y + 1, inner, 1, tl_bevel)
    _svg_rect(g, x + f, y + 2, inner, 2, interior)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-topright"})
    _svg_rect(g, rx, y, f, f, interior)
    _svg_rect(g, rx, y, f, 1, border)
    _svg_rect(g, rx + 3, y, 1, f, border)
    _svg_rect(g, rx + 3, y, 1, 1, corner)
    _svg_rect(g, rx, y + 1, 2, 1, tl_bevel)
    _svg_rect(g, rx + 2, y + 1, 1, 3, br_bevel)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-left"})
    _svg_rect(g, x, y + f, 1, inner, border)
    _svg_rect(g, x + 1, y + f, 1, inner, tl_bevel)
    _svg_rect(g, x + 2, y + f, 2, inner, interior)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-right"})
    _svg_rect(g, rx, y + f, 2, inner, interior)
    _svg_rect(g, rx + 2, y + f, 1, inner, br_bevel)
    _svg_rect(g, rx + 3, y + f, 1, inner, border)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottomleft"})
    _svg_rect(g, x, by, f, f, interior)
    _svg_rect(g, x, by, 1, f, border)
    _svg_rect(g, x, by + 3, f, 1, border)
    _svg_rect(g, x, by + 3, 1, 1, corner)
    _svg_rect(g, x + 1, by, 1, 3, tl_bevel)
    _svg_rect(g, x + 2, by + 2, 2, 1, br_bevel)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottom"})
    _svg_rect(g, x + f, by, inner, 2, interior)
    _svg_rect(g, x + f, by + 2, inner, 1, br_bevel)
    _svg_rect(g, x + f, by + 3, inner, 1, border)

    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": f"{prefix}-bottomright"})
    _svg_rect(g, rx, by, f, f, interior)
    _svg_rect(g, rx, by + 3, f, 1, border)
    _svg_rect(g, rx + 3, by, 1, f, border)
    _svg_rect(g, rx + 3, by + 3, 1, 1, corner)
    _svg_rect(g, rx, by + 2, 3, 1, br_bevel)
    _svg_rect(g, rx + 2, by, 1, 2, br_bevel)


def _add_grip(parent: ET.Element, elem_id: str, x: int, y: int, dot_color: str, hi_color: str, bg_clear: str) -> None:
    g = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": elem_id})
    _svg_rect(g, x, y, 12, 12, bg_clear, "fill-opacity:0")
    for dy in (2, 5, 8):
        for dx in (2, 5, 8):
            _svg_rect(g, x + dx + 1, y + dy + 1, 1, 1, hi_color)
            _svg_rect(g, x + dx, y + dy, 1, 1, dot_color)


def _add_tooltip_corner_frame(
    parent: ET.Element,
    cx: int,
    cy: int,
    which: str,
    *,
    fill: str,
    border: str,
    accent_left: str,
    hi: str,
    sh: str,
) -> None:
    s2 = 0.70710678
    if which == "tl":
        fill_d = f"M {cx + 3},{cy} H {cx + 4} V {cy + 4} H {cx} V {cy + 3} A 3,3 0 0 1 {cx + 3},{cy} Z"
        border_d = (
            f"M {cx + 3},{cy} H {cx + 4} V {cy + 1} H {cx + 3}"
            f" A 2,2 0 0 0 {cx + 1},{cy + 3} V {cy + 4} H {cx} V {cy + 3}"
            f" A 3,3 0 0 1 {cx + 3},{cy} Z"
        )
        bevel_parts = [
            (
                f"M {cx + 3},{cy + 1} H {cx + 4} V {cy + 2} H {cx + 3}"
                f" A 1,1 0 0 0 {cx + 2},{cy + 3} V {cy + 4} H {cx + 1} V {cy + 3}"
                f" A 2,2 0 0 1 {cx + 3},{cy + 1} Z",
                hi,
                "0.85",
            ),
        ]
        _svg_path(parent, fill_d, f"fill:{fill};stroke:none")
        for bd, bcol, bop in bevel_parts:
            _svg_path(parent, bd, f"fill:{bcol};fill-opacity:{bop};stroke:none")
        _svg_path(parent, border_d, f"fill:{border};stroke:none")
        _svg_rect(parent, cx + 1, cy + 2, 2, 2, accent_left)
        return
    elif which == "tr":
        ox, oy = cx + 1 + 2 * s2, cy + 3 - 2 * s2
        ix, iy = cx + 1 + s2, cy + 3 - s2
        fill_d = f"M {cx},{cy} H {cx + 1} A 3,3 0 0 1 {cx + 4},{cy + 3} V {cy + 4} H {cx} Z"
        border_d = (
            f"M {cx},{cy} H {cx + 1} A 3,3 0 0 1 {cx + 4},{cy + 3} V {cy + 4}"
            f" H {cx + 3} V {cy + 3} A 2,2 0 0 0 {cx + 1},{cy + 1} H {cx} Z"
        )
        bevel_parts = [
            (
                f"M {cx},{cy + 1} H {cx + 1} A 2,2 0 0 1 {ox:.4f},{oy:.4f}"
                f" L {ix:.4f},{iy:.4f} A 1,1 0 0 0 {cx + 1},{cy + 2} H {cx} Z",
                hi,
                "0.85",
            ),
            (
                f"M {ox:.4f},{oy:.4f} A 2,2 0 0 1 {cx + 3},{cy + 3} V {cy + 4}"
                f" H {cx + 2} V {cy + 3} A 1,1 0 0 0 {ix:.4f},{iy:.4f} Z",
                sh,
                "0.65",
            ),
        ]
    elif which == "bl":
        ox, oy = cx + 3 - 2 * s2, cy + 1 + 2 * s2
        ix, iy = cx + 3 - s2, cy + 1 + s2
        fill_d = f"M {cx},{cy} H {cx + 4} V {cy + 4} H {cx + 3} A 3,3 0 0 1 {cx},{cy + 1} Z"
        border_d = (
            f"M {cx},{cy} H {cx + 1} V {cy + 1} A 2,2 0 0 0 {cx + 3},{cy + 3}"
            f" H {cx + 4} V {cy + 4} H {cx + 3} A 3,3 0 0 1 {cx},{cy + 1} Z"
        )
        bevel_parts = [
            (
                f"M {cx + 1},{cy} H {cx + 2} V {cy + 1} A 1,1 0 0 0 {ix:.4f},{iy:.4f}"
                f" L {ox:.4f},{oy:.4f} A 2,2 0 0 1 {cx + 1},{cy + 1} Z",
                hi,
                "0.85",
            ),
            (
                f"M {ox:.4f},{oy:.4f} A 2,2 0 0 0 {cx + 3},{cy + 3} H {cx + 4}"
                f" V {cy + 2} H {cx + 3} A 1,1 0 0 1 {ix:.4f},{iy:.4f} Z",
                sh,
                "0.65",
            ),
        ]
        _svg_path(parent, fill_d, f"fill:{fill};stroke:none")
        for bd, bcol, bop in bevel_parts:
            _svg_path(parent, bd, f"fill:{bcol};fill-opacity:{bop};stroke:none")
        _svg_path(parent, border_d, f"fill:{border};stroke:none")
        _svg_rect(parent, cx + 1, cy, 2, 2, accent_left)
        return
    else:
        fill_d = f"M {cx},{cy} H {cx + 4} V {cy + 1} A 3,3 0 0 1 {cx + 1},{cy + 4} H {cx} Z"
        border_d = (
            f"M {cx + 3},{cy} H {cx + 4} V {cy + 1} A 3,3 0 0 1 {cx + 1},{cy + 4}"
            f" H {cx} V {cy + 3} H {cx + 1} A 2,2 0 0 0 {cx + 3},{cy + 1} Z"
        )
        bevel_parts = [
            (
                f"M {cx + 2},{cy} H {cx + 3} V {cy + 1} A 2,2 0 0 1 {cx + 1},{cy + 3}"
                f" H {cx} V {cy + 2} H {cx + 1} A 1,1 0 0 0 {cx + 2},{cy + 1} Z",
                sh,
                "0.65",
            ),
        ]

    _svg_path(parent, fill_d, f"fill:{fill};stroke:none")
    for bd, bcol, bop in bevel_parts:
        _svg_path(parent, bd, f"fill:{bcol};fill-opacity:{bop};stroke:none")
    _svg_path(parent, border_d, f"fill:{border};stroke:none")


def _add_tooltip_widgets(root: ET.Element, variant: dict, base_y: int, is_dark: bool) -> None:
    """Add 21-element Kvantum tooltip 9-patch + shadow + hints with Sophora gold left accent."""
    defs = root.find(f"{{{SVG_NS}}}defs")
    if defs is None:
        raise ValueError("Missing <defs> in SVG")

    s = variant["surfaces"]
    ink = variant["ink"]
    d = variant["dyes"]

    fill = s["tooltip_bg"]
    border = s["border_dark"] if is_dark else s["border_mid"]
    hi = s["border_light"]
    sh = s["border_mid"] if is_dark else s["window_alt"]
    accent_left = d["sophora"]["primary"]
    shadow_ink = ink["shadow"]

    f, inner, r = 4, 32, 3
    nx, ny = 24, base_y
    nrx, nby = nx + f + inner, ny + f + inner

    tt_group = ET.SubElement(root, f"{{{SVG_NS}}}g", {"id": "natural-dyes-tooltip-widgets"})

    ET.SubElement(
        tt_group,
        f"{{{SVG_NS}}}rect",
        {"id": "tooltip-normal", "x": str(nx + f), "y": str(ny + f), "width": str(inner), "height": str(inner), "style": f"fill:{fill};stroke:none"},
    )

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-normal-top"})
    _svg_rect(g, nx + f, ny, inner, f, fill)
    _svg_rect(g, nx + f, ny, inner, 1, border)
    _svg_rect(g, nx + f, ny + 1, inner, 1, hi, "fill-opacity:0.85")

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-normal-bottom"})
    _svg_rect(g, nx + f, nby, inner, f, fill)
    _svg_rect(g, nx + f, nby + 2, inner, 1, sh, "fill-opacity:0.65")
    _svg_rect(g, nx + f, nby + 3, inner, 1, border)

    # Sophora gold left accent bar on tooltip-normal-left
    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-normal-left"})
    _svg_rect(g, nx, ny + f, f, inner, fill)
    _svg_rect(g, nx, ny + f, 1, inner, border)
    _svg_rect(g, nx + 1, ny + f, 2, inner, accent_left)

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-normal-right"})
    _svg_rect(g, nrx, ny + f, f, inner, fill)
    _svg_rect(g, nrx + 2, ny + f, 1, inner, sh, "fill-opacity:0.65")
    _svg_rect(g, nrx + 3, ny + f, 1, inner, border)

    for which, cx, cy in [("tl", nx, ny), ("tr", nrx, ny), ("bl", nx, nby), ("br", nrx, nby)]:
        suffix = {"tl": "topleft", "tr": "topright", "bl": "bottomleft", "br": "bottomright"}[which]
        g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": f"tooltip-normal-{suffix}"})
        _svg_rect(g, cx, cy, f, f, fill, "fill-opacity:0")
        _add_tooltip_corner_frame(g, cx, cy, which, fill=fill, border=border, accent_left=accent_left, hi=hi, sh=sh)

    # Shadow slices
    st, sl, sr, sb = 4, 6, 6, 6
    sx, sy = 120, base_y - 4
    fx0, fx1, fx2, fx3, fx4 = sx + sl, sx + sl + f, sx + sl + f + inner, sx + sl + f + inner + f, sx + sl + f + inner + f + sr
    fy0, fy1, fy2, fy3, fy4 = sy + st, sy + st + f, sy + st + f + inner, sy + st + f + inner + f, sy + st + f + inner + f + sb

    def _add_lin(gid: str, x1: float, y1: float, x2: float, y2: float, peak: float) -> None:
        lg = ET.SubElement(
            defs,
            f"{{{SVG_NS}}}linearGradient",
            {"id": gid, "gradientUnits": "userSpaceOnUse", "x1": f"{x1:g}", "y1": f"{y1:g}", "x2": f"{x2:g}", "y2": f"{y2:g}"},
        )
        ET.SubElement(lg, f"{{{SVG_NS}}}stop", {"offset": "0", "style": f"stop-color:{shadow_ink};stop-opacity:{peak:g}"})
        ET.SubElement(lg, f"{{{SVG_NS}}}stop", {"offset": "0.5", "style": f"stop-color:{shadow_ink};stop-opacity:{peak * 0.35:g}"})
        ET.SubElement(lg, f"{{{SVG_NS}}}stop", {"offset": "1", "style": f"stop-color:{shadow_ink};stop-opacity:0"})

    def _add_rad(gid: str, cx: float, cy: float, rx: float, ry: float, peak: float) -> None:
        io = r / max(rx, ry)
        rg = ET.SubElement(
            defs,
            f"{{{SVG_NS}}}radialGradient",
            {"id": gid, "gradientUnits": "userSpaceOnUse", "cx": "0", "cy": "0", "r": "1", "gradientTransform": f"translate({cx:g},{cy:g}) scale({rx:g},{ry:g})"},
        )
        ET.SubElement(rg, f"{{{SVG_NS}}}stop", {"offset": "0", "style": f"stop-color:{shadow_ink};stop-opacity:{peak:g}"})
        ET.SubElement(rg, f"{{{SVG_NS}}}stop", {"offset": f"{io:.4f}", "style": f"stop-color:{shadow_ink};stop-opacity:{peak:g}"})
        mo = io + (1.0 - io) * 0.5
        ET.SubElement(rg, f"{{{SVG_NS}}}stop", {"offset": f"{mo:.4f}", "style": f"stop-color:{shadow_ink};stop-opacity:{peak * 0.35:g}"})
        ET.SubElement(rg, f"{{{SVG_NS}}}stop", {"offset": "1", "style": f"stop-color:{shadow_ink};stop-opacity:0"})

    pfx = "ndDark" if is_dark else "ndLight"
    peak_scale = 1.45 if is_dark else 1.0
    _add_lin(f"{pfx}TtShadowTop", fx1, fy0, fx1, sy, 0.16 * peak_scale)
    _add_lin(f"{pfx}TtShadowBottom", fx1, fy3, fx1, fy4, 0.28 * peak_scale)
    _add_lin(f"{pfx}TtShadowLeft", fx0, fy1, sx, fy1, 0.20 * peak_scale)
    _add_lin(f"{pfx}TtShadowRight", fx3, fy1, fx4, fy1, 0.22 * peak_scale)
    _add_rad(f"{pfx}TtShadowTL", fx0 + r, fy0 + r, r + sl, r + st, 0.18 * peak_scale)
    _add_rad(f"{pfx}TtShadowTR", fx3 - r, fy0 + r, r + sr, r + st, 0.19 * peak_scale)
    _add_rad(f"{pfx}TtShadowBL", fx0 + r, fy3 - r, r + sl, r + sb, 0.24 * peak_scale)
    _add_rad(f"{pfx}TtShadowBR", fx3 - r, fy3 - r, r + sr, r + sb, 0.26 * peak_scale)

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-shadow-top"})
    _svg_rect(g, fx1, sy, inner, st + f, fill, "fill-opacity:0")
    _svg_rect(g, fx1, sy, inner, st, f"url(#{pfx}TtShadowTop)")
    _svg_rect(g, fx1, fy0, inner, f, fill)
    _svg_rect(g, fx1, fy0, inner, 1, border)
    _svg_rect(g, fx1, fy0 + 1, inner, 1, hi, "fill-opacity:0.85")

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-shadow-bottom"})
    _svg_rect(g, fx1, fy2, inner, f + sb, fill, "fill-opacity:0")
    _svg_rect(g, fx1, fy3, inner, sb, f"url(#{pfx}TtShadowBottom)")
    _svg_rect(g, fx1, fy2, inner, f, fill)
    _svg_rect(g, fx1, fy2 + 2, inner, 1, sh, "fill-opacity:0.65")
    _svg_rect(g, fx1, fy2 + 3, inner, 1, border)

    # Sophora gold left accent bar on tooltip-shadow-left
    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-shadow-left"})
    _svg_rect(g, sx, fy1, sl + f, inner, fill, "fill-opacity:0")
    _svg_rect(g, sx, fy1, sl, inner, f"url(#{pfx}TtShadowLeft)")
    _svg_rect(g, fx0, fy1, f, inner, fill)
    _svg_rect(g, fx0, fy1, 1, inner, border)
    _svg_rect(g, fx0 + 1, fy1, 2, inner, accent_left)

    g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": "tooltip-shadow-right"})
    _svg_rect(g, fx2, fy1, f + sr, inner, fill, "fill-opacity:0")
    _svg_rect(g, fx3, fy1, sr, inner, f"url(#{pfx}TtShadowRight)")
    _svg_rect(g, fx2, fy1, f, inner, fill)
    _svg_rect(g, fx2 + 2, fy1, 1, inner, sh, "fill-opacity:0.65")
    _svg_rect(g, fx2 + 3, fy1, 1, inner, border)

    for which, suffix, gx, gy, gw, gh, cx, cy, grad in [
        ("tl", "topleft", sx, sy, sl + f, st + f, fx0, fy0, f"url(#{pfx}TtShadowTL)"),
        ("tr", "topright", fx2, sy, f + sr, st + f, fx2, fy0, f"url(#{pfx}TtShadowTR)"),
        ("bl", "bottomleft", sx, fy2, sl + f, f + sb, fx0, fy2, f"url(#{pfx}TtShadowBL)"),
        ("br", "bottomright", fx2, fy2, f + sr, f + sb, fx2, fy2, f"url(#{pfx}TtShadowBR)"),
    ]:
        g = ET.SubElement(tt_group, f"{{{SVG_NS}}}g", {"id": f"tooltip-shadow-{suffix}"})
        _svg_rect(g, gx, gy, gw, gh, fill, "fill-opacity:0")
        _svg_rect(g, gx, gy, gw, gh, grad)
        _add_tooltip_corner_frame(g, cx, cy, which, fill=fill, border=border, accent_left=accent_left, hi=hi, sh=sh)

    for hid, hx, hy, hw, hh in [
        ("tooltip-shadow-hint-top", 200, base_y, 2, st),
        ("tooltip-shadow-hint-bottom", 206, base_y, 2, sb),
        ("tooltip-shadow-hint-left", 212, base_y, sl, 2),
        ("tooltip-shadow-hint-right", 222, base_y, sr, 2),
    ]:
        ET.SubElement(
            tt_group,
            f"{{{SVG_NS}}}rect",
            {"id": hid, "x": str(hx), "y": str(hy), "width": str(hw), "height": str(hh), "style": "fill:#b74aff;stroke:none"},
        )


def _apply_balanced_craft_overrides(root: ET.Element, variant: dict, is_dark: bool) -> None:
    """Apply all 6 Balanced Craft natural-dye accents directly to named Kvantum SVG elements."""
    defs = root.find(f"{{{SVG_NS}}}defs")
    if defs is None:
        raise ValueError("Missing <defs> in SVG")

    s = variant["surfaces"]
    d = variant["dyes"]

    # Shared gradients for Balanced Craft 6-dye controls
    _add_lin_grad_stops(
        defs,
        "naturalDyesProgressGrad",
        [("0", d["onion"]["primary"]), ("1", d["sophora"]["bright"])],
        vertical=False,
    )
    _add_lin_grad_stops(
        defs,
        "naturalDyesSliderGrad",
        [("0", d["onion"]["primary"]), ("1", d["onion"]["bright"])],
        vertical=False,
    )
    _add_lin_grad_stops(
        defs,
        "naturalDyesGallnutGrad",
        [("0", s["gallnut_wash_bot"]), ("1", s["gallnut_wash_top"])],
        vertical=True,
    )
    _add_lin_grad_stops(
        defs,
        "naturalDyesUnfocusedSelGrad",
        [("0", s["sel_unfocused_bot"]), ("1", s["sel_unfocused_top"])],
        vertical=True,
    )
    _add_lin_grad_stops(
        defs,
        "naturalDyesIndigoSelGrad",
        [("0", d["indigo"]["blend"]), ("1", d["indigo"]["primary"])],
        vertical=True,
    )
    _add_lin_grad_stops(
        defs,
        "naturalDyesDancheongGrad",
        [("0", d["dancheong"]["blend"]), ("0.55", d["dancheong"]["primary"]), ("1", d["dancheong"]["dark"])],
        vertical=True,
    )
    _add_lin_grad_stops(
        defs,
        "naturalDyesOnionFocusGrad",
        [("0", d["onion"]["bright"]), ("1", d["onion"]["primary"])],
        vertical=True,
    )

    if not is_dark:
        # 1. KvOxygen Light: Checkboxes & Radios -> Dancheong Pine glyphs
        for eid in ("checkbox-checked-normal", "radio-checked-normal"):
            el = root.find(f".//*[@id='{eid}']")
            if el is not None:
                _set_fill_recursive(el, d["dancheong"]["primary"])

        # 2. Active Tab top -> 3px Sophora Gold accent stripe
        tab_top = root.find(".//*[@id='tab-toggled-top']")
        if tab_top is not None:
            _svg_rect(tab_top, 172, 7.5002, 32, 3, d["sophora"]["primary"])

        # 3. LineEdit focus & Button focus -> Onion Skin border
        le_left = root.find(".//*[@id='lineedit-focused-left']")
        if le_left is not None:
            for node in le_left.iter():
                st = node.attrib.get("style", "")
                if "#3e6e8a" in st.lower():
                    node.attrib["style"] = _replace_style_prop(st, "fill", d["onion"]["hover"])

        btn_focus_top = root.find(".//*[@id='button-focused-top']")
        if btn_focus_top is not None:
            for node in btn_focus_top.iter():
                st = node.attrib.get("style", "")
                if "url(#lineargradient5552)" in st.lower():
                    node.attrib["style"] = _replace_style_prop(st, "fill", "url(#naturalDyesOnionFocusGrad)")

        # 4. Unfocused itemview-toggled -> Muted Indigo Slate (high contrast vs #F5F1E8)
        for gid in ("linearGradient6720", "linearGradient6722", "linearGradient6421"):
            el = root.find(f".//*[@id='{gid}']")
            if el is not None:
                el.attrib[f"{{{XLINK_NS}}}href"] = "#naturalDyesUnfocusedSelGrad"
        for eid in (
            "itemview-toggled-top", "itemview-toggled-topleft", "itemview-toggled-topright",
            "itemview-toggled-bottom", "itemview-toggled-bottomleft", "itemview-toggled-bottomright",
        ):
            el = root.find(f".//*[@id='{eid}']")
            if el is not None:
                el.attrib["style"] = f"fill:{s['sel_unfocused_border']};fill-rule:evenodd"
    else:
        # 1. KvDark: Checked Checkbox & Radio -> Dancheong Pine fill
        cb = root.find(".//*[@id='checkbox-checked-normal']")
        if cb is not None:
            first_rect = cb.find(f"{{{SVG_NS}}}rect")
            if first_rect is not None:
                first_rect.attrib["style"] = _replace_style_prop(first_rect.attrib.get("style", ""), "fill", "url(#naturalDyesDancheongGrad)")
        rb = root.find(".//*[@id='radio-checked-normal']")
        if rb is not None:
            for node in rb.iter():
                st = node.attrib.get("style", "")
                if "radialgradient4629" in st.lower():
                    node.attrib["style"] = _replace_style_prop(st, "fill", d["dancheong"]["blend"])
                elif "lineargradient4625" in st.lower():
                    node.attrib["style"] = _replace_style_prop(st, "fill", "url(#naturalDyesDancheongGrad)")

        # 2. Active Tab top -> 3px Sophora Gold accent stripe
        tab_top = root.find(".//*[@id='tab-toggled-top']")
        if tab_top is not None:
            _svg_rect(tab_top, 270, 1225, 32.5, 3, d["sophora"]["primary"])

        # 3. LineEdit focus borders -> Onion Skin
        for elem in root.iter():
            eid = elem.attrib.get("id", "")
            if eid.startswith("lineedit-focused-") or eid.startswith("border-lineedit-focused-"):
                for node in elem.iter():
                    st = node.attrib.get("style", "")
                    if "#554d45" in st.lower():
                        node.attrib["style"] = _replace_style_prop(st, "fill", d["onion"]["hover"])

        # 4. Button focus rim -> subtle Onion Skin
        for elem in root.iter():
            eid = elem.attrib.get("id", "")
            if eid.startswith("button-focused-") and eid.endswith(("top", "bottom", "left", "right")):
                for node in elem.iter():
                    st = node.attrib.get("style", "")
                    if "radialgradient" in st.lower():
                        node.attrib["style"] = _replace_style_prop(st, "fill", "url(#naturalDyesOnionFocusGrad)")

        # 5. Unfocused itemview-toggled -> Muted Indigo Slate (high contrast vs #F5F1E8)
        for elem in root.iter():
            eid = elem.attrib.get("id", "")
            if eid == "itemview-toggled":
                _set_fill_recursive(elem, "url(#naturalDyesUnfocusedSelGrad)")
            elif eid.startswith("itemview-toggled-"):
                _set_fill_recursive(elem, s["sel_unfocused_border"])

        # 6. Focused itemview-pressed & menuitem-toggled -> Indigo (instead of KvDark silver)
        for elem in root.iter():
            eid = elem.attrib.get("id", "")
            if eid.startswith("itemview-pressed") or eid.startswith("menuitem-toggled"):
                _set_fill_recursive(elem, "url(#naturalDyesIndigoSelGrad)")

    # Shared Balanced Craft overrides (both Light & Dark):
    # - Progress bar -> Onion Skin -> Sophora Gold gradient
    # - Slider active track -> Onion Skin amber gradient
    for elem in root.iter():
        eid = elem.attrib.get("id", "")
        if eid.startswith("progress-pattern-normal"):
            _set_fill_recursive(elem, "url(#naturalDyesProgressGrad)")
        elif eid.startswith("slider-toggled-"):
            _set_fill_recursive(elem, "url(#naturalDyesSliderGrad)")


def _build_svg_variant(src_svg: pathlib.Path, out_svg: pathlib.Path, variant: dict, hex6_map: dict[str, str], hex3_map: dict[str, str], is_dark: bool) -> None:
    text = src_svg.read_text(encoding="utf-8")

    # Sanity-check every 6-digit hex token is mapped or protected
    found6 = {m.lower() for m in re.findall(r"#[0-9a-fA-F]{6}", text)}
    unmapped6 = sorted(found6 - set(hex6_map) - PROTECTED_HEX)
    if unmapped6:
        raise ValueError(f"Unmapped 6-digit hex colors in {src_svg.name}: {unmapped6}")

    hex6_re = re.compile(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])")
    text = hex6_re.sub(lambda m: m.group(0).lower() if m.group(0).lower() in PROTECTED_HEX else hex6_map[m.group(0).lower()], text)

    hex3_pat = "|".join(re.escape(k.lstrip("#")) for k in hex3_map)
    hex3_re = re.compile(rf"#(?:{hex3_pat})(?![0-9a-fA-F])", re.IGNORECASE)
    text = hex3_re.sub(lambda m: hex3_map[m.group(0).lower()], text)

    root = ET.fromstring(text)
    _apply_balanced_craft_overrides(root, variant, is_dark)

    # Remove incomplete/existing scrollbar, grip, and tooltip elements
    removed = 0
    for parent in list(root.iter()):
        for child in list(parent):
            eid = child.attrib.get("id", "")
            if (
                eid.startswith("groove-normal")
                or eid.startswith("scrollbarslider-")
                or eid.startswith("grip-")
                or eid.startswith("tooltip-")
            ):
                parent.remove(child)
                removed += 1

    base_h = int(float(root.attrib.get("height", "1230")))
    sb_y = base_h + 34
    tt_y = base_h + 110
    root.attrib["width"] = "450"
    root.attrib["height"] = str(base_h + 210)

    s = variant["surfaces"]
    d = variant["dyes"]
    sb_group = ET.SubElement(root, f"{{{SVG_NS}}}g", {"id": "natural-dyes-scrollbar-widgets"})

    # Gallnut-tinted scrollbar trough
    _add_groove_9patch(
        sb_group,
        "groove-normal",
        24,
        sb_y,
        interior=s["gallnut_trough"],
        outer=s["border_dark"] if is_dark else s["gallnut_wash_border"],
        shadow=s["border_dark"] if is_dark else s["border_mid"],
        rim=s["border_light"],
    )
    # Normal raised Plastique thumb
    _add_slider_9patch(
        sb_group,
        "scrollbarslider-normal",
        84,
        sb_y,
        interior=s["button_bg"],
        border=s["border_dark"],
        tl_bevel=s["button_top"],
        br_bevel=s["button_bottom"],
        corner=s["gallnut_trough"],
    )
    # Hover thumb with Onion Skin border
    _add_slider_9patch(
        sb_group,
        "scrollbarslider-focused",
        148,
        sb_y,
        interior=s["gallnut_wash_top"],
        border=d["onion"]["hover"],
        tl_bevel=s["border_light"],
        br_bevel=d["onion"]["bright"] if is_dark else d["onion"]["primary"],
        corner=s["gallnut_trough"],
    )
    # Pressed thumb in Indigo
    _add_slider_9patch(
        sb_group,
        "scrollbarslider-pressed",
        212,
        sb_y,
        interior=d["indigo"]["primary"],
        border=d["indigo"]["dark"],
        tl_bevel=d["indigo"]["dark"],
        br_bevel=d["indigo"]["blend"],
        corner=s["gallnut_trough"],
    )
    _add_grip(sb_group, "grip-normal", 284, sb_y + 10, s["border_dark"] if not is_dark else s["ink_fallback"] if "ink_fallback" in s else variant["ink"]["secondary"], s["border_light"], s["window_bg"])
    _add_grip(sb_group, "grip-focused", 316, sb_y + 10, d["onion"]["hover"], s["border_light"], s["window_bg"])
    _add_grip(sb_group, "grip-pressed", 348, sb_y + 10, d["indigo"]["text"], d["indigo"]["dark"], s["window_bg"])

    _add_tooltip_widgets(root, variant, tt_y, is_dark)

    out_text = ET.tostring(root, encoding="unicode", xml_declaration=False)
    attribution = (
        f"<!-- {variant['name']} Kvantum SVG: derived from Tsu Jan's GPLv3 "
        f"{src_svg.name} nine-patch geometry, remapped to the Natural Dyes Balanced Craft "
        "6-dye palette (zero pure white, black, or neutral grey), with complete 16px "
        "Plastique scrollbars and Sophora-accented tooltips. -->\n"
    )
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(attribution + out_text, encoding="utf-8")
    print(f"Wrote {out_svg} ({len(out_text)} bytes, replaced {removed} legacy scrollbar/tooltip nodes)")


def _build_kvconfig_variant(src_kv: pathlib.Path, out_kv: pathlib.Path, variant: dict, is_dark: bool) -> None:
    s = variant["surfaces"]
    ink = variant["ink"]
    d = variant["dyes"]
    sem = variant["semantic"]

    general_overrides = {
        **GENERAL_OVERRIDES_BASE,
        "author": "Natural Dyes Theme",
        "comment": f"{variant['name']} ({variant['subtitle']}) — Smooth Plastique 3D with Balanced Craft 6-dye accents",
    }

    general_colors = {
        "window.color": s["window_bg"],
        "base.color": s["view_bg"],
        "alt.base.color": s["view_alt"],
        "button.color": s["button_bg"],
        "light.color": s["border_light"],
        "mid.light.color": s["border_mid_light"],
        "dark.color": s["border_dark"],
        "mid.color": s["border_mid"],
        "highlight.color": d["indigo"]["primary"],
        "inactive.highlight.color": s["sel_unfocused_bot"],
        "text.color": ink["primary"],
        "window.text.color": ink["primary"],
        "button.text.color": ink["primary"],
        "disabled.text.color": ink["disabled"],
        "tooltip.base.color": s["tooltip_bg"],
        "tooltip.text.color": ink["primary"],
        "highlight.text.color": d["indigo"]["text"],
        "link.color": sem["link"],
        "link.visited.color": sem["visited"],
        "progress.indicator.text.color": d["sophora"]["text_dark"],
    }

    section_overrides = {
        "IndicatorSpinBox": [
            "inherits=PanelButtonCommand",
            "indicator.element=arrow",
            "frame.top=3",
            "frame.bottom=3",
            "frame.left=3",
            "frame.right=3",
            "indicator.size=10",
            "text.margin.left=5",
            "text.margin.right=5",
            f"text.normal.color={ink['primary']}",
        ],
        "ItemView": [
            "inherits=PanelButtonCommand",
            "text.margin=true",
            "frame.element=itemview",
            "interior.element=itemview",
            "frame.top=2",
            "frame.bottom=2",
            "frame.left=2",
            "frame.right=2",
            "text.margin.top=0",
            "text.margin.bottom=0",
            "text.margin.left=2",
            "text.margin.right=2",
            f"text.normal.color={ink['primary']}",
            f"text.focus.color={sem['link']}",
            f"text.press.color={d['indigo']['text']}",
            f"text.toggle.color={d['indigo']['text']}",
            "frame.expansion=6",
        ],
        "LineEdit": [
            "inherits=PanelButtonCommand",
            "frame.element=lineedit",
            "interior.element=lineedit",
            "text.margin.left=5",
            "text.margin.right=5",
        ],
        "Scrollbar": [
            "inherits=PanelButtonCommand",
            "indicator.element=arrow",
            "indicator.size=12",
            "frame.expansion=0",
        ],
        "ScrollbarGroove": [
            "inherits=PanelButtonCommand",
            "frame=true",
            "interior=true",
            "frame.element=groove",
            "interior.element=groove",
            "frame.top=3",
            "frame.bottom=3",
            "frame.left=3",
            "frame.right=3",
            "frame.expansion=0",
        ],
        "ScrollbarSlider": [
            "inherits=PanelButtonCommand",
            "frame=true",
            "interior=true",
            "frame.element=scrollbarslider",
            "interior.element=scrollbarslider",
            "indicator.element=grip",
            "indicator.size=10",
            "frame.top=4",
            "frame.bottom=4",
            "frame.left=4",
            "frame.right=4",
            "frame.expansion=0",
        ],
        "ToolTip": [
            "inherits=GenericFrame",
            "frame.top=4",
            "frame.bottom=4",
            "frame.left=5",
            "frame.right=4",
            "interior=true",
            "text.shadow=0",
            "text.margin=0",
            f"text.normal.color={ink['primary']}",
            "interior.element=tooltip",
            "frame.element=tooltip",
            "frame.expansion=0",
        ],
    }

    kv_color_map = {
        "black": "#26211d" if not is_dark else "#181411",
        "white": "#f5f1e8" if not is_dark else "#f2ece0",
        "#000000": ink["shadow"],
        "#ffffff": s["border_light"],
        "#00000073": f"{ink['shadow']}73",
        "#000000c8": f"{ink['shadow']}C8",
        "#0052aa": sem["link"],
        "#0057ae": sem["link"],
        "#787878": ink["secondary"],
        "#a0a0a0": ink["disabled"],
        "#452886": sem["visited"],
        "#2eb8e6": sem["link"],
        "#ff6666": sem["negative"],
        "#c3c3c3": d["indigo"]["primary"],
        "#b9b9b9": s["gallnut_wash_bot"],
        "#3d3d3e": s["window_bg"],
        "#2e2e2e": s["view_bg"],
        "#383838": s["view_alt"],
        "#646464": s["border_light"],
        "#555555": s["border_mid_light"],
        "#1e1e1e": s["border_dark"],
        "#3c3c3c": s["border_mid"],
    }

    lines = src_kv.read_text(encoding="utf-8").splitlines()
    out_lines: list[str] = [
        f"# {variant['name']} Kvantum 1.1.6 configuration",
        f"# Derived from Tsu Jan's {src_kv.name} with Plastique 3D + Balanced Craft 6-dye palette.",
        "",
    ]
    section = ""
    seen_general: set[str] = set()
    seen_colors: set[str] = set()
    seen_sections: set[str] = set()

    def flush_general() -> None:
        for k, v in general_overrides.items():
            if k not in seen_general:
                out_lines.append(f"{k}={v}")
                seen_general.add(k)

    def flush_colors() -> None:
        for k, v in general_colors.items():
            if k not in seen_colors:
                out_lines.append(f"{k}={v}")
                seen_colors.add(k)

    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if section == "%General":
                flush_general()
            elif section == "GeneralColors":
                flush_colors()
            section = stripped[1:-1]
            seen_sections.add(section)
            out_lines.append(raw)
            if section in section_overrides:
                out_lines.extend(section_overrides[section])
            continue

        if section in section_overrides:
            if stripped == "":
                out_lines.append(raw)
            continue

        if "=" in raw and not stripped.startswith("#"):
            key, val = raw.split("=", 1)
            ks, vs = key.strip(), val.strip()

            if section == "%General" and ks in general_overrides:
                out_lines.append(f"{ks}={general_overrides[ks]}")
                seen_general.add(ks)
                continue
            if section == "GeneralColors" and ks in general_colors:
                out_lines.append(f"{ks}={general_colors[ks]}")
                seen_colors.add(ks)
                continue
            if "color" in ks.lower():
                vl = vs.lower()
                if vl in kv_color_map:
                    out_lines.append(f"{ks}={kv_color_map[vl]}")
                    continue
                # Remap any leftover neutral #RRGGBB colors
                if re.fullmatch(r"#[0-9a-f]{6}", vl):
                    r, g, b = (int(vl[i : i + 2], 16) for i in (1, 3, 5))
                    if r == g == b:
                        out_lines.append(f"{ks}={ink['primary'] if r > 127 else ink['shadow']}")
                        continue
                # Special dark-text override for progress bar text or normal button text
                if ks == "text.toggle.color" and not is_dark:
                    out_lines.append(f"{ks}={ink['primary']}")
                    continue
                if ks == "text.toggle.color" and is_dark:
                    out_lines.append(f"{ks}={ink['primary']}")
                    continue

        out_lines.append(raw)

    if section == "%General":
        flush_general()
    elif section == "GeneralColors":
        flush_colors()

    for sec_name, sec_lines in section_overrides.items():
        if sec_name not in seen_sections:
            out_lines.append("")
            out_lines.append(f"[{sec_name}]")
            out_lines.extend(sec_lines)

    out_text = "\n".join(out_lines) + "\n"
    out_kv.parent.mkdir(parents=True, exist_ok=True)
    out_kv.write_text(out_text, encoding="utf-8")
    print(f"Wrote {out_kv} ({len(out_text)} bytes)")


def main() -> int:
    palette = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))

    # Light variant (KvOxygen -> Hanok Granite & Hanji)
    light_dir = ROOT / "kvantum" / "NaturalDyesLight"
    _build_svg_variant(SRC_LIGHT_SVG, light_dir / "NaturalDyesLight.svg", palette["light"], LIGHT_HEX6_MAP, LIGHT_HEX3_MAP, is_dark=False)
    _build_kvconfig_variant(SRC_LIGHT_KV, light_dir / "NaturalDyesLight.kvconfig", palette["light"], is_dark=False)

    # Dark variant (KvDark -> Hanok Walnut)
    dark_dir = ROOT / "kvantum" / "NaturalDyesDark"
    _build_svg_variant(SRC_DARK_SVG, dark_dir / "NaturalDyesDark.svg", palette["dark"], DARK_HEX6_MAP, DARK_HEX3_MAP, is_dark=True)
    _build_kvconfig_variant(SRC_DARK_KV, dark_dir / "NaturalDyesDark.kvconfig", palette["dark"], is_dark=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
