#!/usr/bin/env python3
"""Generate Global Theme preview thumbnails (preview.png + fullscreenpreview.jpg)
for both Natural Dyes Dark and Natural Dyes Light from palette.json.

Renders a crisp 1344x756 transparent SVG desktop overlay via rsvg-convert and
composites it over each variant's default 1344x756 landscape wallpaper with ffmpeg.
Zero pure white (#FFFFFF), zero pure black (#000000), and zero neutral R==G==B greys.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette.json"


def _darken(hx: str, factor: float) -> str:
    """Match Qt.darker(color, factor) approximation while keeping RGB non-neutral."""
    clean = hx.lstrip("#")
    r, g, b = (int(clean[i : i + 2], 16) for i in (0, 2, 4))
    r = max(1, min(254, round(r / factor)))
    g = max(1, min(254, round(g / factor)))
    b = max(1, min(254, round(b / factor)))
    if r == g == b:
        r = max(1, r - 1)
    return f"#{r:02X}{g:02X}{b:02X}"


def _tint_mix(hex_a: str, hex_b: str, t: float) -> str:
    ca, cb = hex_a.lstrip("#"), hex_b.lstrip("#")
    ra, ga, ba = (int(ca[i : i + 2], 16) for i in (0, 2, 4))
    rb, gb, bb = (int(cb[i : i + 2], 16) for i in (0, 2, 4))
    r = max(1, min(254, round(ra + (rb - ra) * t)))
    g = max(1, min(254, round(ga + (gb - ga) * t)))
    b = max(1, min(254, round(ba + (bb - ba) * t)))
    if r == g == b:
        r = max(1, r - 1)
    return f"#{r:02X}{g:02X}{b:02X}"


def _silk_ribbons_svg(x: float, y: float, h: float, is_active: bool, left_end: str, right_start: str, clip_id: str) -> str:
    """Option C: Sub-Vertical Silk Ribbons (색동) scaled identically to main.qml."""
    w = round(h * (116.0 / 28.0))
    sx = w / 116.0
    sy = h / 28.0

    if is_active:
        p = {
            "b1": "#2E6B57",  # Dancheong Pine
            "b2": "#E3AA24",  # Sophora Gold
            "b3": "#C86D22",  # Onion Skin
            "b4": "#9A3D3F",  # Sappan Crimson
            "b5": "#9C8472",  # Gallnut
            "ink": "#1E262B",
            "chalk": "#F5F1E8",
            "alpha": 0.94,
        }
    else:
        p = {
            "b1": "#7C6352",  # Gallnut
            "b2": "#C99532",  # Muted Sophora
            "b3": "#A85D2B",  # Soft Onion
            "b4": "#705378",  # Plum
            "b5": "#466E7C",  # Muted Indigo-teal
            "ink": "#361D1E",
            "chalk": "#F2E9E4",
            "alpha": 0.80,
        }

    return f"""
      <g clip-path="url(#{clip_id})" transform="translate({x:g},{y:g}) scale({sx:.5f},{sy:.5f})">
        <rect x="0" y="0" width="116" height="28" fill="{left_end}"/>
        <polygon points="82,0 116,0 116,28 73,28" fill="{right_start}"/>
        <g opacity="{p['alpha']}">
          <polygon points="24,0 28,0 19,28 15,28" fill="{p['b1']}" fill-opacity="0.82"/>
          <polygon points="32,0 44,0 35,28 23,28" fill="{p['b5']}"/>
          <polygon points="44,0 56,0 47,28 35,28" fill="{p['b4']}"/>
          <polygon points="56,0 64,0 55,28 47,28" fill="{p['b3']}"/>
          <polygon points="64,0 70,0 61,28 55,28" fill="{p['b2']}"/>
          <polygon points="70,0 82,0 73,28 61,28" fill="{p['b1']}"/>
          <polygon points="86,0 89.5,0 80.5,28 77,28" fill="{p['b2']}" fill-opacity="0.86"/>
          <line x1="32" y1="0" x2="23" y2="28" stroke="{p['chalk']}" stroke-opacity="0.72" stroke-width="0.9"/>
          <line x1="44" y1="0" x2="35" y2="28" stroke="{p['ink']}" stroke-opacity="0.78" stroke-width="0.85"/>
          <line x1="56" y1="0" x2="47" y2="28" stroke="{p['ink']}" stroke-opacity="0.78" stroke-width="0.85"/>
          <line x1="64" y1="0" x2="55" y2="28" stroke="{p['chalk']}" stroke-opacity="0.65" stroke-width="0.75"/>
          <line x1="70" y1="0" x2="61" y2="28" stroke="{p['ink']}" stroke-opacity="0.78" stroke-width="0.8"/>
          <line x1="82" y1="0" x2="73" y2="28" stroke="{p['chalk']}" stroke-opacity="0.75" stroke-width="0.9"/>
        </g>
      </g>
    """


def _caption_buttons_svg(right_x: float, cy: float, size: float, fg: str, hi: str, sh: str, is_active: bool) -> str:
    """Low-profile flush Washi/Plastik caption buttons (_, □, ×)."""
    gap = 3
    border_op = 0.36 if is_active else 0.26
    top_op = 0.10 if is_active else 0.07
    bot_op = 0.05 if is_active else 0.04
    parts = []
    for i, kind in enumerate(("close", "max", "min")):
        bx = right_x - (i + 1) * size - i * gap
        by = cy - size / 2
        cx = bx + size / 2
        my = by + size / 2
        if kind == "min":
            glyph = f'<line x1="{cx - 4:.1f}" y1="{my + 3.2:.1f}" x2="{cx + 4:.1f}" y2="{my + 3.2:.1f}" stroke="{fg}" stroke-width="1.6" stroke-linecap="square"/>'
        elif kind == "max":
            glyph = (
                f'<rect x="{cx - 4:.1f}" y="{my - 3.5:.1f}" width="8" height="7" fill="none" stroke="{fg}" stroke-width="1.2"/>'
                f'<rect x="{cx - 4:.1f}" y="{my - 3.5:.1f}" width="8" height="2" fill="{fg}"/>'
            )
        else:
            glyph = (
                f'<path d="M {cx - 3.5:.1f},{my - 3.5:.1f} L {cx + 3.5:.1f},{my + 3.5:.1f} '
                f'M {cx + 3.5:.1f},{my - 3.5:.1f} L {cx - 3.5:.1f},{my + 3.5:.1f}" '
                f'stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>'
            )
        parts.append(
            f'<g>'
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{size:.1f}" height="{size:.1f}" rx="2" '
            f'fill="url(#capBtnGrad_{"act" if is_active else "inact"})" '
            f'stroke="{hi}" stroke-opacity="{border_op}" stroke-width="1"/>'
            f'{glyph}'
            f'</g>'
        )
    return "\n".join(parts)


def build_overlay_svg(v: dict, is_dark: bool) -> str:
    s = v["surfaces"]
    ink = v["ink"]
    d = v["dyes"]

    hi = s["border_light"]
    sh = ink["shadow"]
    walnut_sh = "#181411" if is_dark else "#211C18"

    # Titlebar two-zone gradient stops matching main.qml (deeper right zone!)
    act_left_start = d["indigo"]["blend"]
    act_left_end = _tint_mix(d["indigo"]["blend"], d["indigo"]["primary"], 0.35)
    act_right_start = _darken(d["indigo"]["primary"], 1.28)
    act_right_end = _darken(d["indigo"]["primary"], 1.50)

    inact_left_start = d["sappan"]["blend"]
    inact_left_end = _tint_mix(d["sappan"]["blend"], d["sappan"]["primary"], 0.35)
    inact_right_start = _darken(d["sappan"]["primary"], 1.28)
    inact_right_end = _darken(d["sappan"]["primary"], 1.50)

    # Window geometry (leaves right third open for Bukhansan peaks, eaves & pine)
    ix, iy, iw, ih, itb = 88, 70, 514, 336, 28
    ax, ay, aw, ah, atb = 204, 174, 608, 374, 30
    inact_sep_w = round(itb * (116.0 / 28.0))
    act_sep_w = round(atb * (116.0 / 28.0))
    inact_sep_x = ix + iw - 4 - 84 - inact_sep_w
    act_sep_x = ax + aw - 4 - 92 - act_sep_w

    # Panel geometry
    px, py, pw, ph = 14, 704, 1316, 40

    # Sidebar & workspace inside active window
    sb_x, sb_y, sb_w, sb_h = ax + 4, ay + atb + 4, 152, ah - atb - 8
    ws_x, ws_y, ws_w, ws_h = sb_x + sb_w, sb_y, aw - 8 - sb_w, sb_h

    # Scrollbar geometry (16px wide on right edge of workspace)
    scr_w = 16
    scr_x = ws_x + ws_w - scr_w
    scr_y = ws_y + 34
    scr_h = ws_h - 38

    # Embossed 3x3 grip dots centered in scrollbar thumb
    thumb_y = scr_y + 22
    thumb_h = 84
    grip_dots = []
    for dy in (-3, 0, 3):
        for dx in (-3, 0, 3):
            gx = scr_x + 8 + dx
            gy = thumb_y + thumb_h / 2 + dy
            grip_dots.append(f'<rect x="{gx + 0.6:.1f}" y="{gy + 0.6:.1f}" width="1.2" height="1.2" fill="{hi}" fill-opacity="0.75"/>')
            grip_dots.append(f'<rect x="{gx:.1f}" y="{gy:.1f}" width="1.2" height="1.2" fill="{s["border_dark"] if not is_dark else ink["secondary"]}"/>')

    # Checkmark & focus accents
    cb_x, cb_y = ws_x + 24, ws_y + 124
    rb_x, rb_y = ws_x + 128, ws_y + 131.5
    sl_x, sl_y, sl_w = ws_x + 24, ws_y + 178, 326
    sl_pct = 0.62
    knob_x = sl_x + sl_w * sl_pct
    pb_x, pb_y, pb_w, pb_h = ws_x + 24, ws_y + 216, 326, 14

    btn_y = ws_y + ws_h - 46
    apply_x = scr_x - 18 - 88
    reset_x = apply_x - 10 - 80

    # Placeholder lines in inactive window
    inact_body_bg = s["view_alt"] if is_dark else s["view_bg"]
    inact_line = "#6D594B" if is_dark else "#D8CEC0"

    sh_scale = 1.45 if is_dark else 1.0
    inact_sh_a = [round(a * sh_scale, 3) for a in (0.04, 0.06, 0.09, 0.13)]
    act_sh_a = [round(a * sh_scale, 3) for a in (0.05, 0.08, 0.12, 0.17)]

    def shadow_rects(x: float, y: float, w: float, h: float, alphas: list[float]) -> str:
        specs = [(10, 5, 9), (7, 4, 7), (4, 3, 5), (2, 2, 4)]
        return "\n".join(
            f'<rect x="{x - exp}" y="{y - exp + oy}" width="{w + exp * 2}" height="{h + exp * 2}" rx="{rad}" '
            f'fill="{walnut_sh}" fill-opacity="{al}"/>'
            for (exp, oy, rad), al in zip(specs, alphas)
        )

    title_label = f"{v['name']} — System Settings"
    inact_header_fg = "#DFD1CC" if is_dark else "#5D4643"

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1344" height="756" viewBox="0 0 1344 756">
  <defs>
    <clipPath id="clipInactTitle">
      <rect x="{ix + 1}" y="{iy + 1}" width="{iw - 2}" height="{itb}"/>
    </clipPath>
    <clipPath id="clipActTitle">
      <rect x="{ax + 1}" y="{ay + 1}" width="{aw - 2}" height="{atb}"/>
    </clipPath>
    <clipPath id="clipInactSep">
      <rect x="0" y="0" width="116" height="28"/>
    </clipPath>
    <clipPath id="clipActSep">
      <rect x="0" y="0" width="116" height="28"/>
    </clipPath>

    <linearGradient id="actLeftGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{act_left_start}"/>
      <stop offset="1" stop-color="{act_left_end}"/>
    </linearGradient>
    <linearGradient id="actRightGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{act_right_start}"/>
      <stop offset="1" stop-color="{act_right_end}"/>
    </linearGradient>
    <linearGradient id="inactLeftGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{inact_left_start}"/>
      <stop offset="1" stop-color="{inact_left_end}"/>
    </linearGradient>
    <linearGradient id="inactRightGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{inact_right_start}"/>
      <stop offset="1" stop-color="{inact_right_end}"/>
    </linearGradient>
    <linearGradient id="titleSheen" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{hi}" stop-opacity="0.12"/>
      <stop offset="0.48" stop-color="{walnut_sh}" stop-opacity="0"/>
      <stop offset="1" stop-color="{walnut_sh}" stop-opacity="0.09"/>
    </linearGradient>

    <linearGradient id="capBtnGrad_act" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{hi}" stop-opacity="0.10"/>
      <stop offset="1" stop-color="{walnut_sh}" stop-opacity="0.05"/>
    </linearGradient>
    <linearGradient id="capBtnGrad_inact" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{hi}" stop-opacity="0.07"/>
      <stop offset="1" stop-color="{walnut_sh}" stop-opacity="0.04"/>
    </linearGradient>

    <linearGradient id="btnNormal" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{s['button_top']}"/>
      <stop offset="0.54" stop-color="{s['button_bg']}"/>
      <stop offset="1" stop-color="{s['button_bottom']}"/>
    </linearGradient>
    <linearGradient id="btnPrimary" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{d['indigo']['blend']}"/>
      <stop offset="0.54" stop-color="{d['indigo']['primary']}"/>
      <stop offset="1" stop-color="{d['indigo']['dark']}"/>
    </linearGradient>
    <linearGradient id="btnSlider" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{s['button_top']}"/>
      <stop offset="0.52" stop-color="{s['button_bg']}"/>
      <stop offset="1" stop-color="{s['button_bottom']}"/>
    </linearGradient>
    <linearGradient id="dancheongGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{d['dancheong']['blend']}"/>
      <stop offset="0.55" stop-color="{d['dancheong']['primary']}"/>
      <stop offset="1" stop-color="{d['dancheong']['dark']}"/>
    </linearGradient>
    <linearGradient id="onionGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{d['onion']['primary']}"/>
      <stop offset="1" stop-color="{d['onion']['bright']}"/>
    </linearGradient>
    <linearGradient id="progressGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{d['onion']['primary']}"/>
      <stop offset="1" stop-color="{d['sophora']['bright']}"/>
    </linearGradient>
    <linearGradient id="gallnutWash" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{s['gallnut_wash_top']}"/>
      <stop offset="1" stop-color="{s['gallnut_wash_bot']}"/>
    </linearGradient>
    <linearGradient id="panelGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{s['header_bg']}"/>
      <stop offset="1" stop-color="{s['window_bg']}"/>
    </linearGradient>
  </defs>

  <!-- ==================== INACTIVE BACKGROUND WINDOW (SAPPAN) ==================== -->
  <g>
    {shadow_rects(ix, iy, iw, ih, inact_sh_a)}
    <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="3" fill="{d['sappan']['primary']}" stroke="{d['sappan']['dark']}" stroke-width="1"/>
    <g clip-path="url(#clipInactTitle)">
      <rect x="{ix + 1}" y="{iy + 1}" width="{inact_sep_x - ix}" height="{itb}" fill="url(#inactLeftGrad)"/>
      <rect x="{inact_sep_x + inact_sep_w - 1}" y="{iy + 1}" width="{ix + iw - (inact_sep_x + inact_sep_w)}" height="{itb}" fill="url(#inactRightGrad)"/>
      {_silk_ribbons_svg(inact_sep_x, iy + 1, itb, False, inact_left_end, inact_right_start, "clipInactSep")}
      <rect x="{ix + 1}" y="{iy + 1}" width="{iw - 2}" height="{itb}" fill="url(#titleSheen)"/>
      <line x1="{ix + 1}" y1="{iy + 1.5}" x2="{ix + iw - 1}" y2="{iy + 1.5}" stroke="{hi}" stroke-opacity="0.28" stroke-width="1"/>
      <line x1="{ix + 1}" y1="{iy + itb + 0.5}" x2="{ix + iw - 1}" y2="{iy + itb + 0.5}" stroke="{d['sappan']['dark']}" stroke-width="1"/>
    </g>
    <text x="{ix + 12}" y="{iy + 19}" font-family="Open Sans, Noto Sans, sans-serif" font-size="13" font-weight="600" fill="{d['sappan']['text']}">Notes — Inactive</text>
    {_caption_buttons_svg(ix + iw - 7, iy + 1 + itb / 2, 19, d['sappan']['text'], hi, sh, False)}

    <!-- Inactive header strip + content -->
    <rect x="{ix + 4}" y="{iy + itb + 2}" width="{iw - 8}" height="24" fill="{s['header_inactive_bg']}"/>
    <text x="{ix + 14}" y="{iy + itb + 18}" font-family="Open Sans, Noto Sans, sans-serif" font-size="11.5" fill="{inact_header_fg}">File    Edit    View    Tools</text>
    <line x1="{ix + 4}" y1="{iy + itb + 26}" x2="{ix + iw - 4}" y2="{iy + itb + 26}" stroke="{s['border_mid']}" stroke-width="1"/>
    <rect x="{ix + 4}" y="{iy + itb + 26}" width="{iw - 8}" height="{ih - itb - 30}" fill="{inact_body_bg}"/>
    <rect x="{ix + 22}" y="{iy + itb + 50}" width="220" height="8" rx="2" fill="{inact_line}" fill-opacity="0.75"/>
    <rect x="{ix + 22}" y="{iy + itb + 68}" width="310" height="6" rx="2" fill="{inact_line}" fill-opacity="0.50"/>
    <rect x="{ix + 22}" y="{iy + itb + 82}" width="268" height="6" rx="2" fill="{inact_line}" fill-opacity="0.45"/>
    <rect x="{ix + 4}" y="{iy + itb + 2}" width="{iw - 8}" height="{ih - itb - 6}" fill="none" stroke="{d['sappan']['dark']}" stroke-opacity="0.55" stroke-width="1"/>
  </g>

  <!-- ==================== ACTIVE FOREGROUND WINDOW (INDIGO) ==================== -->
  <g>
    {shadow_rects(ax, ay, aw, ah, act_sh_a)}
    <rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="3" fill="{d['indigo']['primary']}" stroke="{d['indigo']['dark']}" stroke-width="1"/>
    <!-- Subtle outer border bevel -->
    <line x1="{ax + 1.5}" y1="{ay + 1.5}" x2="{ax + aw - 1.5}" y2="{ay + 1.5}" stroke="{hi}" stroke-opacity="0.38" stroke-width="1"/>
    <line x1="{ax + 1.5}" y1="{ay + 1.5}" x2="{ax + 1.5}" y2="{ay + ah - 1.5}" stroke="{hi}" stroke-opacity="0.38" stroke-width="1"/>

    <!-- Two-zone Indigo Titlebar + Option C Silk Ribbons -->
    <g clip-path="url(#clipActTitle)">
      <rect x="{ax + 1}" y="{ay + 1}" width="{act_sep_x - ax}" height="{atb}" fill="url(#actLeftGrad)"/>
      <rect x="{act_sep_x + act_sep_w - 1}" y="{ay + 1}" width="{ax + aw - (act_sep_x + act_sep_w)}" height="{atb}" fill="url(#actRightGrad)"/>
      {_silk_ribbons_svg(act_sep_x, ay + 1, atb, True, act_left_end, act_right_start, "clipActSep")}
      <rect x="{ax + 1}" y="{ay + 1}" width="{aw - 2}" height="{atb}" fill="url(#titleSheen)"/>
      <line x1="{ax + 1}" y1="{ay + 1.5}" x2="{ax + aw - 1}" y2="{ay + 1.5}" stroke="{hi}" stroke-opacity="0.36" stroke-width="1"/>
      <line x1="{ax + 1}" y1="{ay + atb + 0.5}" x2="{ax + aw - 1}" y2="{ay + atb + 0.5}" stroke="{d['indigo']['dark']}" stroke-width="1"/>
    </g>
    <text x="{ax + 14}" y="{ay + 20.5}" font-family="Open Sans, Noto Sans, sans-serif" font-size="13.5" font-weight="600" fill="{d['indigo']['text']}">{title_label}</text>
    {_caption_buttons_svg(ax + aw - 8, ay + 1 + atb / 2, 20, d['indigo']['text'], hi, sh, True)}

    <!-- Inner client area -->
    <rect x="{sb_x}" y="{sb_y}" width="{aw - 8}" height="{ah - atb - 8}" fill="{s['window_bg']}"/>

    <!-- Left Sidebar (Indigo focused + Gallnut unfocused wash) -->
    <rect x="{sb_x}" y="{sb_y}" width="{sb_w}" height="{sb_h}" fill="{s['view_alt']}"/>
    <line x1="{sb_x + sb_w}" y1="{sb_y}" x2="{sb_x + sb_w}" y2="{sb_y + sb_h}" stroke="{s['border_mid']}" stroke-width="1"/>

    <rect x="{sb_x + 8}" y="{sb_y + 12}" width="{sb_w - 16}" height="32" rx="3" fill="url(#btnPrimary)" stroke="{d['indigo']['dark']}" stroke-width="1"/>
    <text x="{sb_x + 20}" y="{sb_y + 32}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" font-weight="600" fill="{d['indigo']['text']}">Appearance</text>

    <rect x="{sb_x + 8}" y="{sb_y + 50}" width="{sb_w - 16}" height="32" rx="3" fill="url(#gallnutWash)" stroke="{s['gallnut_wash_border']}" stroke-width="1"/>
    <text x="{sb_x + 20}" y="{sb_y + 70}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" fill="{ink['primary']}">Window Style</text>

    <text x="{sb_x + 20}" y="{sb_y + 108}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" fill="{ink['secondary']}">Fonts</text>
    <text x="{sb_x + 20}" y="{sb_y + 144}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" fill="{ink['secondary']}">Colors</text>

    <!-- Attached Plastique Tabs with 3px Sophora Gold active stripe -->
    <rect x="{ws_x + 16}" y="{ws_y + 10}" width="84" height="25" rx="3" fill="{s['window_bg']}" stroke="{s['border_dark']}" stroke-width="1"/>
    <rect x="{ws_x + 17}" y="{ws_y + 11}" width="82" height="3" fill="{d['sophora']['primary']}"/>
    <rect x="{ws_x + 17}" y="{ws_y + 32}" width="82" height="5" fill="{s['window_bg']}"/>
    <text x="{ws_x + 33}" y="{ws_y + 27}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12" font-weight="600" fill="{ink['primary']}">Controls</text>

    <rect x="{ws_x + 104}" y="{ws_y + 13}" width="72" height="22" rx="3" fill="{s['window_alt']}" stroke="{s['border_mid']}" stroke-width="1"/>
    <text x="{ws_x + 122}" y="{ws_y + 28}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12" fill="{ink['secondary']}">Colors</text>

    <!-- Tab panel frame -->
    <rect x="{ws_x + 12}" y="{ws_y + 34}" width="{ws_w - scr_w - 18}" height="{ws_h - 46}" rx="3" fill="{s['window_bg']}" stroke="{s['border_dark']}" stroke-width="1"/>
    <line x1="{ws_x + 100}" y1="{ws_y + 34}" x2="{ws_x + 16}" y2="{ws_y + 34}" stroke="{s['window_bg']}" stroke-width="2"/>

    <!-- Focused LineEdit with Onion Skin ring (5px padding) -->
    <text x="{ws_x + 24}" y="{ws_y + 62}" font-family="Open Sans, Noto Sans, sans-serif" font-size="11.5" fill="{ink['secondary']}">Typography &amp; Font</text>
    <rect x="{ws_x + 22}" y="{ws_y + 69}" width="228" height="32" rx="4" fill="none" stroke="{d['onion']['focus']}" stroke-opacity="0.32" stroke-width="3"/>
    <rect x="{ws_x + 24}" y="{ws_y + 71}" width="224" height="28" rx="3" fill="{s['view_bg']}" stroke="{d['onion']['focus']}" stroke-width="1.3"/>
    <text x="{ws_x + 32}" y="{ws_y + 89.5}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" fill="{ink['primary']}">Open Sans 10.5pt</text>

    <!-- Dancheong Pine Checkbox & Radio Toggle -->
    <rect x="{cb_x}" y="{cb_y}" width="15" height="15" rx="2.5" fill="url(#dancheongGrad)" stroke="{d['dancheong']['dark']}" stroke-width="1"/>
    <path d="M {cb_x + 3.2},{cb_y + 7.5} L {cb_x + 6.4},{cb_y + 10.8} L {cb_x + 11.8},{cb_y + 4.3}" fill="none" stroke="{d['dancheong']['text']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="{cb_x + 22}" y="{cb_y + 12}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12" fill="{ink['primary']}">Smooth</text>

    <circle cx="{rb_x}" cy="{rb_y}" r="7.5" fill="{s['view_bg']}" stroke="{d['dancheong']['dark']}" stroke-width="1.2"/>
    <circle cx="{rb_x}" cy="{rb_y}" r="4" fill="url(#dancheongGrad)"/>
    <text x="{rb_x + 14}" y="{rb_y + 4.5}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12" fill="{ink['primary']}">Balanced Craft</text>

    <!-- Grooved Slider with Onion Skin active fill -->
    <text x="{sl_x}" y="{sl_y - 10}" font-family="Open Sans, Noto Sans, sans-serif" font-size="11.5" fill="{ink['secondary']}">Plastique Bevel Depth</text>
    <rect x="{sl_x}" y="{sl_y}" width="{sl_w}" height="7" rx="3.5" fill="{s['gallnut_trough']}" stroke="{s['border_dark']}" stroke-width="1"/>
    <rect x="{sl_x + 1}" y="{sl_y + 1}" width="{sl_w * sl_pct:.1f}" height="5" rx="2.5" fill="url(#onionGrad)"/>
    <circle cx="{knob_x:.1f}" cy="{sl_y + 3.5}" r="8.5" fill="url(#btnNormal)" stroke="{s['border_dark']}" stroke-width="1.2"/>
    <circle cx="{knob_x:.1f}" cy="{sl_y + 3.5}" r="6.5" fill="none" stroke="{hi}" stroke-opacity="0.7" stroke-width="1"/>

    <!-- Progress bar (Onion Skin -> Sophora Gold) -->
    <rect x="{pb_x}" y="{pb_y}" width="{pb_w}" height="{pb_h}" rx="3" fill="{s['gallnut_trough']}" stroke="{s['border_dark']}" stroke-width="1"/>
    <rect x="{pb_x + 2}" y="{pb_y + 2}" width="{pb_w * 0.72:.1f}" height="{pb_h - 4}" rx="2" fill="url(#progressGrad)"/>
    <line x1="{pb_x + 3}" y1="{pb_y + 2.5}" x2="{pb_x + pb_w * 0.72:.1f}" y2="{pb_y + 2.5}" stroke="{hi}" stroke-opacity="0.38" stroke-width="1"/>

    <!-- Reset & Primary Indigo Apply Buttons -->
    <rect x="{reset_x}" y="{btn_y}" width="80" height="29" rx="3" fill="url(#btnNormal)" stroke="{s['border_dark']}" stroke-width="1"/>
    <line x1="{reset_x + 2}" y1="{btn_y + 1.5}" x2="{reset_x + 78}" y2="{btn_y + 1.5}" stroke="{hi}" stroke-opacity="0.65" stroke-width="1"/>
    <text x="{reset_x + 40}" y="{btn_y + 19}" text-anchor="middle" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" font-weight="500" fill="{ink['primary']}">Reset</text>

    <rect x="{apply_x}" y="{btn_y}" width="88" height="29" rx="3" fill="url(#btnPrimary)" stroke="{d['indigo']['dark']}" stroke-width="1"/>
    <line x1="{apply_x + 2}" y1="{btn_y + 1.5}" x2="{apply_x + 86}" y2="{btn_y + 1.5}" stroke="{hi}" stroke-opacity="0.38" stroke-width="1"/>
    <text x="{apply_x + 44}" y="{btn_y + 19}" text-anchor="middle" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" font-weight="600" fill="{d['indigo']['text']}">Apply</text>

    <!-- 16px Plastique Scrollbar (Gallnut trough + arrows + 3x3 grip dots) -->
    <rect x="{scr_x}" y="{scr_y}" width="{scr_w}" height="{scr_h}" fill="{s['gallnut_trough']}" stroke="{s['border_mid']}" stroke-width="1"/>
    <rect x="{scr_x}" y="{scr_y}" width="{scr_w}" height="16" fill="url(#btnNormal)" stroke="{s['border_mid']}" stroke-width="1"/>
    <path d="M {scr_x + 8},{scr_y + 5.5} L {scr_x + 11.5},{scr_y + 10.5} L {scr_x + 4.5},{scr_y + 10.5} Z" fill="{ink['primary']}"/>
    <rect x="{scr_x}" y="{scr_y + scr_h - 16}" width="{scr_w}" height="16" fill="url(#btnNormal)" stroke="{s['border_mid']}" stroke-width="1"/>
    <path d="M {scr_x + 8},{scr_y + scr_h - 5.5} L {scr_x + 11.5},{scr_y + scr_h - 10.5} L {scr_x + 4.5},{scr_y + scr_h - 10.5} Z" fill="{ink['primary']}"/>
    <rect x="{scr_x + 1}" y="{thumb_y}" width="{scr_w - 2}" height="{thumb_h}" rx="2" fill="url(#btnSlider)" stroke="{s['border_dark']}" stroke-width="1"/>
    {''.join(grip_dots)}

    <!-- Inner frame hairline -->
    <rect x="{ax + 3.5}" y="{ay + atb + 3.5}" width="{aw - 7}" height="{ah - atb - 7}" fill="none" stroke="{d['indigo']['dark']}" stroke-opacity="0.55" stroke-width="1"/>
  </g>

  <!-- ==================== BOTTOM PLASMA 6 PANEL ==================== -->
  <g>
    <rect x="{px - 2}" y="{py - 3}" width="{pw + 4}" height="{ph + 6}" rx="5" fill="{walnut_sh}" fill-opacity="{0.28 if is_dark else 0.14}"/>
    <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="4" fill="url(#panelGrad)" fill-opacity="0.95" stroke="{s['border_dark'] if is_dark else s['border_mid']}" stroke-width="1"/>
    <line x1="{px + 2}" y1="{py + 1.5}" x2="{px + pw - 2}" y2="{py + 1.5}" stroke="{hi}" stroke-opacity="{0.45 if is_dark else 0.72}" stroke-width="1"/>

    <!-- Launcher button (tri-dye silk bars) -->
    <rect x="{px + 8}" y="{py + 6}" width="32" height="28" rx="3" fill="url(#btnNormal)" stroke="{s['border_dark']}" stroke-width="1"/>
    <rect x="{px + 16}" y="{py + 12}" width="4" height="16" rx="1" fill="{d['indigo']['primary']}"/>
    <rect x="{px + 22}" y="{py + 12}" width="4" height="16" rx="1" fill="{d['sophora']['primary']}"/>
    <rect x="{px + 28}" y="{py + 12}" width="4" height="16" rx="1" fill="{d['sappan']['primary']}"/>

    <!-- Active Taskbar Button (Indigo 3px bar) -->
    <rect x="{px + 48}" y="{py + 6}" width="176" height="28" rx="3" fill="{d['indigo']['soft']}" stroke="{d['indigo']['primary']}" stroke-width="1"/>
    <rect x="{px + 49}" y="{py + 30.5}" width="174" height="3" rx="1" fill="{d['indigo']['primary']}"/>
    <text x="{px + 64}" y="{py + 24.5}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" font-weight="600" fill="{ink['primary']}">System Settings</text>

    <!-- Open Inactive Taskbar Button (Sappan 2px bar) -->
    <rect x="{px + 232}" y="{py + 6}" width="140" height="28" rx="3" fill="url(#btnNormal)" stroke="{s['border_mid']}" stroke-width="1"/>
    <rect x="{px + 233}" y="{py + 31.5}" width="138" height="2" rx="0.5" fill="{d['sappan']['primary']}"/>
    <text x="{px + 248}" y="{py + 24.5}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" fill="{ink['primary']}">Notes</text>

    <!-- Attention Taskbar Button (Sophora Gold 3px bar) -->
    <rect x="{px + 380}" y="{py + 6}" width="132" height="28" rx="3" fill="{'#4D3E24' if is_dark else '#F4E4CE'}" stroke="{d['sophora']['primary']}" stroke-width="1"/>
    <rect x="{px + 381}" y="{py + 30.5}" width="130" height="3" rx="1" fill="{d['sophora']['primary']}"/>
    <text x="{px + 396}" y="{py + 24.5}" font-family="Open Sans, Noto Sans, sans-serif" font-size="12.5" font-weight="600" fill="{ink['primary']}">Konsole</text>

    <!-- Right Tray: Dancheong OK dot + Clock -->
    <circle cx="{px + pw - 68}" cy="{py + 20}" r="4.5" fill="{d['dancheong']['blend'] if is_dark else d['dancheong']['primary']}"/>
    <text x="{px + pw - 16}" y="{py + 25}" text-anchor="end" font-family="Open Sans, Noto Sans, sans-serif" font-size="13" font-weight="600" fill="{ink['primary']}">17:10</text>
  </g>
</svg>
"""


def build_variant(v: dict, laf_id: str, wp_id: str, is_dark: bool) -> None:
    wp_png = ROOT / "wallpaper" / wp_id / "contents" / "images" / "1344x756.png"
    out_dir = ROOT / "look-and-feel" / laf_id / "contents" / "previews"
    out_dir.mkdir(parents=True, exist_ok=True)
    full_jpg = out_dir / "fullscreenpreview.jpg"
    thumb_png = out_dir / "preview.png"

    svg_text = build_overlay_svg(v, is_dark)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = pathlib.Path(tmp)
        svg_file = tmp_path / "overlay.svg"
        ov_png = tmp_path / "overlay.png"
        svg_file.write_text(svg_text, encoding="utf-8")

        subprocess.run(
            ["rsvg-convert", "-w", "1344", "-h", "756", "-o", str(ov_png), str(svg_file)],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(wp_png),
                "-i", str(ov_png),
                "-filter_complex", "[0:v][1:v]overlay=0:0",
                "-q:v", "2",
                str(full_jpg),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(full_jpg),
                "-vf", "scale=640:360:flags=lanczos",
                str(thumb_png),
            ],
            check=True,
        )

    print(f"Built previews for {laf_id}: {full_jpg.name} ({full_jpg.stat().st_size // 1024} KB), {thumb_png.name} ({thumb_png.stat().st_size // 1024} KB)")


def main() -> int:
    palette = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    build_variant(palette["dark"], "org.naturaldyes.dark.desktop", "NaturalDyesDark", is_dark=True)
    build_variant(palette["light"], "org.naturaldyes.light.desktop", "NaturalDyesLight", is_dark=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
