#!/usr/bin/env python3
"""Generate unpacked Chrome/Chromium Manifest V3 themes (Light & Dark) from palette.json.

Option 1 (Smooth Indigo / Sappan Frame) with clean Hanji Paper (Light) /
Hanok Walnut (Dark) New Tab Pages, designed to pair cleanly with KWin's
Dancheong system titlebar ("Use system title bar and borders").

Zero pure white (#FFFFFF), zero pure black (#000000), and zero neutral greys (R==G==B).
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette.json"
OUT_ROOT = ROOT / "chrome-theme"


FRAME_SHEENS = {
    "light": {
        "frame": ("#376682", "#2C5770", "#274E65"),
        "frame_inactive": ("#9E3133", "#8E2426", "#7E1E20"),
    },
    "dark": {
        "frame": ("#3D6D88", "#33607A", "#2B536A"),
        "frame_inactive": ("#903638", "#802B2D", "#702325"),
    },
}


def validate_hex(hx: str) -> str:
    clean = hx.strip().lstrip("#")
    if len(clean) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", clean):
        raise ValueError(f"Expected 6-digit hex color, got {hx!r}")
    r, g, b = (int(clean[i : i + 2], 16) for i in (0, 2, 4))
    if (r == 255 and g == 255 and b == 255) or (r == 0 and g == 0 and b == 0) or (r == g == b):
        raise ValueError(f"Disallowed pure white/black/neutral grey color: #{clean}")
    return f"#{clean.upper()}"


def hex_to_rgb_list(hx: str) -> list[int]:
    valid = validate_hex(hx).lstrip("#")
    return [int(valid[i : i + 2], 16) for i in (0, 2, 4)]


def relative_luminance(hx: str) -> float:
    r, g, b = (c / 255.0 for c in hex_to_rgb_list(hx))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = sorted((relative_luminance(c1), relative_luminance(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def assert_svg_clean(svg: str) -> None:
    for m in re.findall(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])", svg):
        validate_hex(m)


def render_svg_to_png(svg: str, out_path: pathlib.Path) -> None:
    assert_svg_clean(svg)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["rsvg-convert", "-o", str(out_path)],
        input=svg.encode("utf-8"),
        check=True,
    )


def build_frame_svg(top: str, mid: str, bot: str, hairline_hex: str, hairline_opacity: float) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="64" height="80" viewBox="0 0 64 80">
  <defs>
    <linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{validate_hex(top)}"/>
      <stop offset="0.45" stop-color="{validate_hex(mid)}"/>
      <stop offset="1" stop-color="{validate_hex(bot)}"/>
    </linearGradient>
  </defs>
  <rect width="64" height="80" fill="url(#sheen)"/>
  <rect width="64" height="1" fill="{validate_hex(hairline_hex)}" fill-opacity="{hairline_opacity}"/>
</svg>
"""


def build_icon_svg(variant: dict) -> str:
    s = variant["surfaces"]
    d = variant["dyes"]
    ink = variant["ink"]

    tile_top = validate_hex(d["indigo"]["blend"])
    tile_bot = validate_hex(d["indigo"]["dark"])
    card_bg = validate_hex(s["view_bg"])
    bar_bg = validate_hex(s["window_bg"])
    border_hi = validate_hex(d["indigo"]["text"])
    shadow = validate_hex(ink["shadow"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <defs>
    <linearGradient id="tileGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{tile_top}"/>
      <stop offset="1" stop-color="{tile_bot}"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="20" y="20" width="88" height="88" rx="14"/>
    </clipPath>
  </defs>
  <rect x="6" y="6" width="116" height="116" rx="26" fill="url(#tileGrad)" stroke="{shadow}" stroke-opacity="0.28" stroke-width="2"/>
  <rect x="7" y="7" width="114" height="114" rx="25" fill="none" stroke="{border_hi}" stroke-opacity="0.24" stroke-width="2"/>
  <g clip-path="url(#cardClip)">
    <rect x="20" y="20" width="88" height="88" fill="{card_bg}"/>
    <rect x="20" y="20" width="88" height="26" fill="{bar_bg}"/>
    <rect x="20" y="45" width="88" height="1.5" fill="{shadow}" fill-opacity="0.18"/>
    <!-- Mini Dancheong 5-dye silk ribbon emblem -->
    <polygon points="34,20 46,20 39,45 27,45" fill="#9C8472"/>
    <polygon points="46,20 59,20 52,45 39,45" fill="#9A3D3F"/>
    <polygon points="59,20 70,20 63,45 52,45" fill="#C86D22"/>
    <polygon points="70,20 80,20 73,45 63,45" fill="#E3AA24"/>
    <polygon points="80,20 93,20 86,45 73,45" fill="#2E6B57"/>
    <!-- Minimal browser chrome lines -->
    <rect x="34" y="60" width="60" height="12" rx="6" fill="{bar_bg}" stroke="{shadow}" stroke-opacity="0.18" stroke-width="1"/>
    <rect x="38" y="82" width="22" height="14" rx="3" fill="{d['indigo']['primary']}" fill-opacity="0.22"/>
    <rect x="66" y="82" width="28" height="14" rx="3" fill="{d['dancheong']['primary']}" fill-opacity="0.22"/>
  </g>
  <rect x="20" y="20" width="88" height="88" rx="14" fill="none" stroke="{shadow}" stroke-opacity="0.24" stroke-width="2"/>
</svg>
"""


def build_variant(key: str, variant: dict, version: str) -> None:
    slug = f"natural-dyes-{key}"
    out_dir = OUT_ROOT / slug
    img_dir = out_dir / "images"
    s = variant["surfaces"]
    d = variant["dyes"]
    ink = variant["ink"]
    sem = variant["semantic"]
    sheens = FRAME_SHEENS[key]

    # WCAG AA contrast checks (>= 4.5:1)
    pairs = [
        ("tab_text on toolbar", ink["primary"], s["window_bg"]),
        ("tab_background_text on frame", d["indigo"]["text"], d["indigo"]["primary"]),
        ("tab_background_text_inactive on frame_inactive", d["sappan"]["text"], d["sappan"]["primary"]),
        ("omnibox_text on omnibox_background", ink["primary"], s["view_bg"]),
        ("ntp_text on ntp_background", ink["primary"], s["view_bg"]),
        ("ntp_link on ntp_background", sem["link"], s["view_bg"]),
    ]
    for label, fg, bg in pairs:
        ratio = contrast_ratio(fg, bg)
        print(f"  [{key}] WCAG {label}: {fg} on {bg} = {ratio:.2f}:1")
        if ratio < 4.5:
            raise SystemExit(f"Contrast check failed for {key} {label}: {ratio:.2f}:1 < 4.5:1")

    # Render PNG assets
    hairline = d["indigo"]["text"]
    render_svg_to_png(
        build_frame_svg(*sheens["frame"], hairline, 0.16),
        img_dir / "theme_frame.png",
    )
    render_svg_to_png(
        build_frame_svg(*sheens["frame_inactive"], hairline, 0.14),
        img_dir / "theme_frame_inactive.png",
    )
    render_svg_to_png(
        build_frame_svg(d["indigo"]["primary"], d["indigo"]["primary"], d["indigo"]["dark"], hairline, 0.14),
        img_dir / "theme_frame_incognito.png",
    )
    render_svg_to_png(
        build_frame_svg(d["sappan"]["primary"], d["sappan"]["primary"], d["sappan"]["dark"], hairline, 0.12),
        img_dir / "theme_frame_incognito_inactive.png",
    )
    render_svg_to_png(
        build_icon_svg(variant),
        img_dir / "icon128.png",
    )

    ntp_name = "Hanji Paper" if key == "light" else "Hanok Walnut"
    manifest = {
        "manifest_version": 3,
        "name": f"{variant['name']} ({variant['subtitle']})",
        "version": version,
        "description": (
            f"Smooth Indigo/Sappan Chrome theme matching {variant['name']} for KDE Plasma 6, "
            f"with a clean {ntp_name} New Tab Page. Pairs seamlessly with KWin's system titlebar."
        ),
        "icons": {
            "128": "images/icon128.png",
        },
        "theme": {
            "images": {
                "theme_frame": "images/theme_frame.png",
                "theme_frame_inactive": "images/theme_frame_inactive.png",
                "theme_frame_incognito": "images/theme_frame_incognito.png",
                "theme_frame_incognito_inactive": "images/theme_frame_incognito_inactive.png",
            },
            "colors": {
                "frame": hex_to_rgb_list(d["indigo"]["primary"]),
                "frame_inactive": hex_to_rgb_list(d["sappan"]["primary"]),
                "frame_incognito": hex_to_rgb_list(d["indigo"]["dark"]),
                "frame_incognito_inactive": hex_to_rgb_list(d["sappan"]["dark"]),
                "toolbar": hex_to_rgb_list(s["window_bg"]),
                "tab_text": hex_to_rgb_list(ink["primary"]),
                "tab_background_text": hex_to_rgb_list(d["indigo"]["text"]),
                "tab_background_text_inactive": hex_to_rgb_list(d["sappan"]["text"]),
                "tab_background_text_incognito": hex_to_rgb_list(d["indigo"]["text"]),
                "tab_background_text_incognito_inactive": hex_to_rgb_list(d["sappan"]["text"]),
                "bookmark_text": hex_to_rgb_list(ink["primary"]),
                "toolbar_button_icon": hex_to_rgb_list(ink["primary"]),
                "omnibox_background": hex_to_rgb_list(s["view_bg"]),
                "omnibox_text": hex_to_rgb_list(ink["primary"]),
                "ntp_background": hex_to_rgb_list(s["view_bg"]),
                "ntp_text": hex_to_rgb_list(ink["primary"]),
                "ntp_link": hex_to_rgb_list(sem["link"]),
                "ntp_header": hex_to_rgb_list(s["header_bg"]),
                "button_background": hex_to_rgb_list(s["button_bg"]),
            },
            "tints": {
                "frame_inactive": [-1, -1, -1],
                "frame_incognito_inactive": [-1, -1, -1],
            },
        },
    }

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {manifest_path}")


def main() -> int:
    palette = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    version = palette["version"]
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    for key in ("light", "dark"):
        print(f"Building Chrome theme: natural-dyes-{key}...")
        build_variant(key, palette[key], version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
