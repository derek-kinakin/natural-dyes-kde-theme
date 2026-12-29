#!/usr/bin/env python3
"""Generate NaturalDyesLight.colors and NaturalDyesDark.colors from palette.json."""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette.json"
OUT_DIR = ROOT / "color-scheme"


def hex_to_rgb(hx: str) -> str:
    clean = hx.lstrip("#")
    if len(clean) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {hx!r}")
    r, g, b = (int(clean[i : i + 2], 16) for i in (0, 2, 4))
    if (r == 255 and g == 255 and b == 255) or (r == 0 and g == 0 and b == 0) or (r == g == b):
        raise ValueError(f"Disallowed pure white/black/neutral grey color: {hx}")
    return f"{r},{g},{b}"


def build_scheme(variant: dict, comp_variant: dict, is_dark: bool) -> str:
    s = variant["surfaces"]
    ink = variant["ink"]
    d = variant["dyes"]
    sem = variant["semantic"]

    c = hex_to_rgb
    hover = c(d["onion"]["hover"])
    focus = c(d["onion"]["focus"])
    fg_active = c(d["indigo"]["blend"] if is_dark else d["indigo"]["dark"])
    fg_inactive = c(ink["secondary"])
    fg_link = c(sem["link"])
    fg_neg = c(sem["negative"])
    fg_neu = c(sem["neutral"])
    fg_norm = c(ink["primary"])
    fg_pos = c(sem["positive"])
    fg_vis = c(sem["visited"])

    # Complementary panel colors (always rich dark hanok walnut)
    comp_bg = c(s["complementary_bg"])
    comp_alt = c(s["complementary_alt"])
    if is_dark:
        comp_fg = fg_norm
        comp_fg_inact = c(ink["secondary"])
        comp_hover = c(d["onion"]["bright"])
        comp_focus = c(d["indigo"]["blend"])
        comp_link = c(sem["link"])
        comp_pos = c(sem["positive"])
        comp_neu = c(sem["neutral"])
        comp_neg = c(sem["negative"])
        comp_vis = c(sem["visited"])
    else:
        cs = comp_variant["ink"]
        cd = comp_variant["dyes"]
        csem = comp_variant["semantic"]
        comp_fg = c(cs["primary"])
        comp_fg_inact = c(cs["secondary"])
        comp_hover = c(cd["onion"]["bright"])
        comp_focus = c(cd["indigo"]["blend"])
        comp_link = c(csem["link"])
        comp_pos = c(csem["positive"])
        comp_neu = c(csem["neutral"])
        comp_neg = c(csem["negative"])
        comp_vis = c(csem["visited"])

    sel_bg = c(d["indigo"]["primary"])
    sel_alt = c(s["sel_unfocused_bot"])
    sel_fg = c(d["indigo"]["text"])

    header_inact_fg = c("#463533" if not is_dark else "#E6D9D5")
    header_inact_inact_fg = c("#735E5B" if not is_dark else "#BCA7A3")
    header_inact_active = c(d["sappan"]["dark"] if not is_dark else d["sappan"]["blend"])
    header_inact_hover = c(d["sappan"]["blend"])
    header_inact_focus = c(d["sappan"]["primary"])

    # Selection foreground tints (always high-contrast against indigo primary)
    sel_fg_inact = c("#EAE4D8")
    sel_fg_link = c("#F2C446")
    sel_fg_neg = c("#F5D3D0")
    sel_fg_neu = c("#F7E1C6")
    sel_fg_pos = c("#CFECE0")
    sel_fg_vis = c("#EAD4E3")

    disabled_color = c(ink["disabled"])
    inact_fx_color = c(d["sappan"]["primary"])

    return f"""# {variant["name"]} KDE Plasma 6 Color Scheme ({variant["subtitle"]})
# Balanced Craft 6-Dye Palette: Indigo active, Sappan inactive, Onion hover/focus,
# Sophora highlights, Gallnut unfocused wash/troughs, Dancheong positive/toggles.
# Zero pure white, zero pure black, and zero neutral greys.

[ColorEffects:Disabled]
Color={disabled_color}
ColorAmount=0
ColorEffect=0
ContrastAmount=0.55
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color={inact_fx_color}
ColorAmount=0.05
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0

[Colors:Button]
BackgroundAlternate={c(s["button_bottom"])}
BackgroundNormal={c(s["button_bg"])}
DecorationFocus={focus}
DecorationHover={hover}
ForegroundActive={fg_active}
ForegroundInactive={fg_inactive}
ForegroundLink={fg_link}
ForegroundNegative={fg_neg}
ForegroundNeutral={fg_neu}
ForegroundNormal={fg_norm}
ForegroundPositive={fg_pos}
ForegroundVisited={fg_vis}

[Colors:Complementary]
BackgroundAlternate={comp_alt}
BackgroundNormal={comp_bg}
DecorationFocus={comp_focus}
DecorationHover={comp_hover}
ForegroundActive={comp_focus}
ForegroundInactive={comp_fg_inact}
ForegroundLink={comp_link}
ForegroundNegative={comp_neg}
ForegroundNeutral={comp_neu}
ForegroundNormal={comp_fg}
ForegroundPositive={comp_pos}
ForegroundVisited={comp_vis}

[Colors:Header]
BackgroundAlternate={c(s["window_bg"])}
BackgroundNormal={c(s["header_bg"])}
DecorationFocus={focus}
DecorationHover={hover}
ForegroundActive={fg_active}
ForegroundInactive={fg_inactive}
ForegroundLink={fg_link}
ForegroundNegative={fg_neg}
ForegroundNeutral={fg_neu}
ForegroundNormal={fg_norm}
ForegroundPositive={fg_pos}
ForegroundVisited={fg_vis}

[Colors:Header][Inactive]
BackgroundAlternate={c(s["header_inactive_alt"])}
BackgroundNormal={c(s["header_inactive_bg"])}
DecorationFocus={header_inact_focus}
DecorationHover={header_inact_hover}
ForegroundActive={header_inact_active}
ForegroundInactive={header_inact_inact_fg}
ForegroundLink={header_inact_active}
ForegroundNegative={fg_neg}
ForegroundNeutral={fg_neu}
ForegroundNormal={header_inact_fg}
ForegroundPositive={fg_pos}
ForegroundVisited={fg_vis}

[Colors:Selection]
BackgroundAlternate={sel_alt}
BackgroundNormal={sel_bg}
DecorationFocus={focus}
DecorationHover={hover}
ForegroundActive={sel_fg}
ForegroundInactive={sel_fg_inact}
ForegroundLink={sel_fg_link}
ForegroundNegative={sel_fg_neg}
ForegroundNeutral={sel_fg_neu}
ForegroundNormal={sel_fg}
ForegroundPositive={sel_fg_pos}
ForegroundVisited={sel_fg_vis}

[Colors:Tooltip]
BackgroundAlternate={c(s["window_bg"])}
BackgroundNormal={c(s["tooltip_bg"])}
DecorationFocus={focus}
DecorationHover={hover}
ForegroundActive={fg_active}
ForegroundInactive={fg_inactive}
ForegroundLink={fg_link}
ForegroundNegative={fg_neg}
ForegroundNeutral={fg_neu}
ForegroundNormal={fg_norm}
ForegroundPositive={fg_pos}
ForegroundVisited={fg_vis}

[Colors:View]
BackgroundAlternate={c(s["view_alt"])}
BackgroundNormal={c(s["view_bg"])}
DecorationFocus={focus}
DecorationHover={hover}
ForegroundActive={fg_active}
ForegroundInactive={fg_inactive}
ForegroundLink={fg_link}
ForegroundNegative={fg_neg}
ForegroundNeutral={fg_neu}
ForegroundNormal={fg_norm}
ForegroundPositive={fg_pos}
ForegroundVisited={fg_vis}

[Colors:Window]
BackgroundAlternate={c(s["window_alt"])}
BackgroundNormal={c(s["window_bg"])}
DecorationFocus={focus}
DecorationHover={hover}
ForegroundActive={fg_active}
ForegroundInactive={fg_inactive}
ForegroundLink={fg_link}
ForegroundNegative={fg_neg}
ForegroundNeutral={fg_neu}
ForegroundNormal={fg_norm}
ForegroundPositive={fg_pos}
ForegroundVisited={fg_vis}

[General]
ColorScheme={variant["id"]}
Name={variant["name"]}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={c(d["indigo"]["primary"])}
activeBlend={c(d["indigo"]["blend"])}
activeForeground={c(d["indigo"]["text"])}
inactiveBackground={c(d["sappan"]["primary"])}
inactiveBlend={c(d["sappan"]["blend"])}
inactiveForeground={c(d["sappan"]["text"])}
"""


def main() -> int:
    palette = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    light_txt = build_scheme(palette["light"], palette["dark"], is_dark=False)
    dark_txt = build_scheme(palette["dark"], palette["dark"], is_dark=True)

    light_path = OUT_DIR / "NaturalDyesLight.colors"
    dark_path = OUT_DIR / "NaturalDyesDark.colors"
    light_path.write_text(light_txt, encoding="utf-8")
    dark_path.write_text(dark_txt, encoding="utf-8")

    print(f"Wrote {light_path} ({len(light_txt)} bytes)")
    print(f"Wrote {dark_path} ({len(dark_txt)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
