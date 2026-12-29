#!/usr/bin/env python3
"""Generate GTK 3 and GTK 4 / Libadwaita CSS overrides (Light & Dark) from palette.json.

Applies smooth Plastique 3D bevels and all 6 Balanced Craft Korean natural-dye accents.
Zero pure white (#FFFFFF), zero pure black (#000000), and zero neutral R==G==B greys.
"""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette.json"


def _rgba(hx: str, alpha: float) -> str:
    c = hx.lstrip("#")
    r, g, b = (int(c[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r}, {g}, {b}, {alpha:.2f})"


def build_gtk3(v: dict, is_dark: bool) -> str:
    s = v["surfaces"]
    ink = v["ink"]
    d = v["dyes"]
    sem = v["semantic"]

    inset_sh = _rgba(ink["shadow"], 0.34 if is_dark else 0.18)
    btn_hi = _rgba(s["border_light"], 0.55 if is_dark else 0.85)
    btn_sh = _rgba(s["border_dark"], 0.38 if is_dark else 0.25)
    focus_ring = _rgba(d["onion"]["focus"], 0.36)
    backdrop_fg = "#e6d9d5" if is_dark else "#463533"

    return f"""/* {v['name']} ({v['subtitle']}) — GTK 3 theme overrides
 * Smooth Plastique 3D bevels with Balanced Craft 6-dye accents.
 * Zero pure white, pure black, or neutral grey.
 */

@define-color theme_bg_color {s['window_bg']};
@define-color theme_fg_color {ink['primary']};
@define-color theme_base_color {s['view_bg']};
@define-color theme_text_color {ink['primary']};
@define-color theme_selected_bg_color {d['indigo']['primary']};
@define-color theme_selected_fg_color {d['indigo']['text']};
@define-color theme_unfocused_bg_color {s['window_bg']};
@define-color theme_unfocused_fg_color {ink['secondary']};
@define-color theme_unfocused_base_color {s['view_alt']};
@define-color theme_unfocused_text_color {ink['primary']};
@define-color theme_unfocused_selected_bg_color {s['sel_unfocused_bot']};
@define-color theme_unfocused_selected_fg_color {d['indigo']['text']};
@define-color borders {s['border_mid']};
@define-color unfocused_borders {s['border_mid']};
@define-color insensitive_bg_color {s['window_alt']};
@define-color insensitive_fg_color {ink['disabled']};
@define-color warning_color {sem['neutral']};
@define-color error_color {sem['negative']};
@define-color success_color {sem['positive']};

window,
.background {{
    background-color: @theme_bg_color;
    color: @theme_fg_color;
}}

headerbar,
.titlebar {{
    background-image: linear-gradient(to bottom, {s['header_bg']}, {s['window_alt']});
    border-bottom: 1px solid {d['sophora']['primary']};
    color: @theme_fg_color;
}}

headerbar:backdrop,
.titlebar:backdrop {{
    background-image: linear-gradient(to bottom, {s['header_inactive_bg']}, {s['header_inactive_alt']});
    border-bottom-color: {d['sappan']['primary']};
    color: {backdrop_fg};
}}

button {{
    background-image: linear-gradient(to bottom, {s['button_top']}, {s['button_bg']} 54%, {s['button_bottom']});
    border: 1px solid {s['border_dark']};
    border-radius: 3px;
    color: @theme_fg_color;
    box-shadow: inset 0 1px 0 {btn_hi}, inset 0 -1px 0 {btn_sh};
}}

button:hover {{
    border-color: {d['onion']['hover']};
    box-shadow: inset 0 1px 0 {btn_hi}, 0 0 0 1px {_rgba(d['onion']['hover'], 0.25)};
}}

button:active,
button:checked {{
    background-image: linear-gradient(to bottom, {s['button_bottom']}, {s['button_bg']} 55%, {s['button_top']});
    border-color: {d['indigo']['primary']};
    color: @theme_fg_color;
    box-shadow: inset 0 1px 2px {inset_sh};
}}

button.suggested-action {{
    background-image: linear-gradient(to bottom, {d['indigo']['blend']}, {d['indigo']['primary']} 54%, {d['indigo']['dark']});
    border-color: {d['indigo']['dark']};
    color: {d['indigo']['text']};
}}

button.destructive-action {{
    background-image: linear-gradient(to bottom, {d['sappan']['blend']}, {d['sappan']['primary']} 54%, {d['sappan']['dark']});
    border-color: {d['sappan']['dark']};
    color: {d['sappan']['text']};
}}

entry,
spinbutton > text {{
    background-color: @theme_base_color;
    color: @theme_text_color;
    border: 1px solid {s['border_dark']};
    border-radius: 3px;
    padding-left: 5px;
    padding-right: 5px;
    box-shadow: inset 0 1px 2px {inset_sh};
}}

entry:focus,
spinbutton:focus-within > text {{
    border-color: {d['onion']['focus']};
    box-shadow: inset 0 1px 2px {inset_sh}, 0 0 0 1px {focus_ring};
}}

checkbutton check:checked,
radiobutton radio:checked,
switch:checked {{
    background-image: linear-gradient(to bottom, {d['dancheong']['blend']}, {d['dancheong']['primary']} 55%, {d['dancheong']['dark']});
    border-color: {d['dancheong']['dark']};
    color: {d['dancheong']['text']};
}}

progressbar progress {{
    background-image: linear-gradient(to right, {d['onion']['primary']}, {d['sophora']['bright']});
    border-radius: 2px;
}}

progressbar trough,
scale trough {{
    background-color: {s['gallnut_trough']};
    border: 1px solid {s['border_dark']};
    border-radius: 3px;
}}

scale highlight {{
    background-image: linear-gradient(to right, {d['onion']['primary']}, {d['onion']['bright']});
    border-radius: 2px;
}}

notebook > header > tabs > tab:checked {{
    background-color: {s['window_bg']};
    border-top: 3px solid {d['sophora']['primary']};
    color: {ink['primary']};
}}

tooltip,
tooltip.background {{
    background-color: {s['tooltip_bg']};
    color: {ink['primary']};
    border: 1px solid {s['border_dark']};
    border-left: 3px solid {d['sophora']['primary']};
    border-radius: 3px;
}}

selection,
*:selected {{
    background-color: @theme_selected_bg_color;
    color: @theme_selected_fg_color;
}}

*:selected:backdrop,
row:selected:backdrop,
treeview.view:selected:backdrop {{
    background-color: @theme_unfocused_selected_bg_color;
    color: @theme_unfocused_selected_fg_color;
}}

scrollbar trough {{
    background-color: {s['gallnut_trough']};
    border: 1px solid {s['border_mid']};
    min-width: 16px;
    min-height: 16px;
}}

scrollbar slider {{
    background-image: linear-gradient(to right, {s['button_top']}, {s['button_bg']} 52%, {s['button_bottom']});
    border: 1px solid {s['border_dark']};
    border-radius: 2px;
}}

scrollbar slider:hover {{
    border-color: {d['onion']['hover']};
}}

scrollbar slider:active {{
    background-color: {d['indigo']['primary']};
    border-color: {d['indigo']['dark']};
}}
"""


def build_gtk4(v: dict, is_dark: bool) -> str:
    s = v["surfaces"]
    ink = v["ink"]
    d = v["dyes"]
    sem = v["semantic"]

    inset_sh = _rgba(ink["shadow"], 0.34 if is_dark else 0.18)
    btn_hi = _rgba(s["border_light"], 0.55 if is_dark else 0.85)
    btn_sh = _rgba(s["border_dark"], 0.38 if is_dark else 0.25)
    focus_ring = _rgba(d["onion"]["focus"], 0.36)
    backdrop_fg = "#e6d9d5" if is_dark else "#463533"

    return f"""/* {v['name']} ({v['subtitle']}) — GTK 4 & Libadwaita theme overrides
 * Smooth Plastique 3D bevels with Balanced Craft 6-dye accents.
 * Zero pure white, pure black, or neutral grey.
 */

@define-color window_bg_color {s['window_bg']};
@define-color window_fg_color {ink['primary']};
@define-color view_bg_color {s['view_bg']};
@define-color view_fg_color {ink['primary']};
@define-color headerbar_bg_color {s['header_bg']};
@define-color headerbar_fg_color {ink['primary']};
@define-color headerbar_border_color {s['border_mid']};
@define-color headerbar_backdrop_color {s['header_inactive_bg']};
@define-color card_bg_color {s['header_bg']};
@define-color card_fg_color {ink['primary']};
@define-color popover_bg_color {s['header_bg']};
@define-color popover_fg_color {ink['primary']};
@define-color dialog_bg_color {s['window_bg']};
@define-color dialog_fg_color {ink['primary']};
@define-color sidebar_bg_color {s['view_alt']};
@define-color sidebar_fg_color {ink['primary']};
@define-color sidebar_backdrop_color {s['window_bg']};
@define-color sidebar_border_color {s['border_mid']};
@define-color accent_bg_color {d['indigo']['primary']};
@define-color accent_fg_color {d['indigo']['text']};
@define-color accent_color {sem['link']};
@define-color destructive_bg_color {d['sappan']['primary']};
@define-color destructive_fg_color {d['sappan']['text']};
@define-color destructive_color {sem['negative']};
@define-color success_bg_color {d['dancheong']['primary']};
@define-color success_fg_color {d['dancheong']['text']};
@define-color warning_bg_color {d['onion']['primary']};
@define-color warning_fg_color {d['onion']['text']};
@define-color borders {s['border_mid']};

window,
.background {{
    background-color: @window_bg_color;
    color: @window_fg_color;
}}

headerbar {{
    background-image: linear-gradient(to bottom, {s['header_bg']}, {s['window_alt']});
    border-bottom: 1px solid {d['sophora']['primary']};
    color: @headerbar_fg_color;
}}

headerbar:backdrop {{
    background-image: linear-gradient(to bottom, {s['header_inactive_bg']}, {s['header_inactive_alt']});
    border-bottom-color: {d['sappan']['primary']};
    color: {backdrop_fg};
}}

button {{
    background-image: linear-gradient(to bottom, {s['button_top']}, {s['button_bg']} 54%, {s['button_bottom']});
    border: 1px solid {s['border_dark']};
    border-radius: 3px;
    color: @window_fg_color;
    box-shadow: inset 0 1px 0 {btn_hi}, inset 0 -1px 0 {btn_sh};
}}

button:hover {{
    border-color: {d['onion']['hover']};
    box-shadow: inset 0 1px 0 {btn_hi}, 0 0 0 1px {_rgba(d['onion']['hover'], 0.25)};
}}

button:active,
button:checked {{
    background-image: linear-gradient(to bottom, {s['button_bottom']}, {s['button_bg']} 55%, {s['button_top']});
    border-color: {d['indigo']['primary']};
    color: @window_fg_color;
    box-shadow: inset 0 1px 2px {inset_sh};
}}

button.suggested-action {{
    background-image: linear-gradient(to bottom, {d['indigo']['blend']}, {d['indigo']['primary']} 54%, {d['indigo']['dark']});
    border-color: {d['indigo']['dark']};
    color: {d['indigo']['text']};
}}

button.destructive-action {{
    background-image: linear-gradient(to bottom, {d['sappan']['blend']}, {d['sappan']['primary']} 54%, {d['sappan']['dark']});
    border-color: {d['sappan']['dark']};
    color: {d['sappan']['text']};
}}

entry,
spinbutton > text {{
    background-color: @view_bg_color;
    color: @view_fg_color;
    border: 1px solid {s['border_dark']};
    border-radius: 3px;
    padding-left: 5px;
    padding-right: 5px;
    box-shadow: inset 0 1px 2px {inset_sh};
}}

entry:focus-within,
spinbutton:focus-within > text {{
    border-color: {d['onion']['focus']};
    box-shadow: inset 0 1px 2px {inset_sh}, 0 0 0 1px {focus_ring};
}}

checkbutton > check:checked,
radiobutton > radio:checked,
switch:checked {{
    background-image: linear-gradient(to bottom, {d['dancheong']['blend']}, {d['dancheong']['primary']} 55%, {d['dancheong']['dark']});
    border-color: {d['dancheong']['dark']};
    color: {d['dancheong']['text']};
}}

progressbar > trough > progress {{
    background-image: linear-gradient(to right, {d['onion']['primary']}, {d['sophora']['bright']});
    border-radius: 2px;
}}

progressbar > trough,
scale > trough {{
    background-color: {s['gallnut_trough']};
    border: 1px solid {s['border_dark']};
    border-radius: 3px;
}}

scale > trough > highlight {{
    background-image: linear-gradient(to right, {d['onion']['primary']}, {d['onion']['bright']});
    border-radius: 2px;
}}

notebook > header > tabs > tab:checked {{
    background-color: {s['window_bg']};
    border-top: 3px solid {d['sophora']['primary']};
    color: {ink['primary']};
}}

tooltip,
tooltip.background {{
    background-color: {s['tooltip_bg']};
    color: {ink['primary']};
    border: 1px solid {s['border_dark']};
    border-left: 3px solid {d['sophora']['primary']};
    border-radius: 3px;
}}

selection {{
    background-color: @accent_bg_color;
    color: @accent_fg_color;
}}

row:selected:backdrop,
listview > row:selected:backdrop {{
    background-color: {s['sel_unfocused_bot']};
    color: {d['indigo']['text']};
}}

scrollbar > range > trough {{
    background-color: {s['gallnut_trough']};
    border: 1px solid {s['border_mid']};
    min-width: 16px;
    min-height: 16px;
}}

scrollbar > range > trough > slider {{
    background-image: linear-gradient(to right, {s['button_top']}, {s['button_bg']} 52%, {s['button_bottom']});
    border: 1px solid {s['border_dark']};
    border-radius: 2px;
}}

scrollbar > range > trough > slider:hover {{
    border-color: {d['onion']['hover']};
}}

scrollbar > range > trough > slider:active {{
    background-color: {d['indigo']['primary']};
    border-color: {d['indigo']['dark']};
}}
"""


def main() -> int:
    palette = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    for ver, builder in [("gtk-3.0", build_gtk3), ("gtk-4.0", build_gtk4)]:
        out_dir = ROOT / "gtk" / ver
        out_dir.mkdir(parents=True, exist_ok=True)
        for key, slug, is_dark in [("light", "natural-dyes-light.css", False), ("dark", "natural-dyes-dark.css", True)]:
            p = out_dir / slug
            content = builder(palette[key], is_dark)
            p.write_text(content, encoding="utf-8")
            print(f"Wrote {p} ({len(content)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
