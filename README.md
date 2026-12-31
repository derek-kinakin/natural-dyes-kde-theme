# Natural Dyes — KDE Plasma 6 Theme Suite

A dual-variant (**Light & Dark**) desktop theme suite for **KDE Plasma 6** inspired by traditional Korean natural dyes and hanok architecture, built on the smooth **Qt Plastique** 3D aesthetic established in `washi-watercolor-kde-theme`.

- **Natural Dyes Dark (`Hanok Walnut`)**: Warm aged walnut timber surfaces (`#2D2824` view / `#3B3530` chrome) with hanji cream ink (`#F2ECE0`).
- **Natural Dyes Light (`Hanok Granite & Hanji`)**: Warm sculpted granite & hanji paper surfaces (`#F5F1E8` view / `#E4DFD5` chrome) with walnut-charcoal ink (`#26211D`).
- **Smooth Chrome**: Clean bevels and gradients only (no surface textures).
- **No Pure White, Black, or Neutral Grey**: Zero `#FFFFFF`, `#000000`, or `R=G=B` greys in all visible theme artwork.

---

## Balanced Craft — 6 Natural Dye Roles

| Dye | Korean | KDE Plasma 6 Roles | Light Hex | Dark Hex |
| :--- | :--- | :--- | :--- | :--- |
| **Indigo** | 쪽 | Active titlebar, primary/default buttons, focused selection, active taskbar bar, links | `#2C5770` | `#33607A` |
| **Sappan** | 소목 | Inactive titlebar, open-window taskbar bar, close-button hover, negative/destructive alerts | `#8E2426` | `#802B2D` |
| **Onion Skin** | 양파껍질 | Hover borders (`DecorationHover`), focus ring (`DecorationFocus`), slider active track, progress start, neutral warnings | `#A64F0E` / `#B55B14` | `#A45011` / `#E38D38` |
| **Sophora** | 괴화 | Active tab `3px` top accent stripe, active titlebar bottom inlay hairline, progress end, tooltip left accent, urgent/attention bar | `#D99B16` | `#E3AA24` |
| **Gallnut** | 오배자 | Unfocused selection warm-taupe wash, recessed scrollbar & groove troughs, inactive titlebar inlay hairline | `#7C6352` / `#D8CEC0` | `#6D594B` / `#443B34` |
| **Dancheong Pine** | 단청 | Checked checkboxes & radio toggles, positive status & progress taskbar bar | `#2E6B57` | `#367A63` |

**Typography Preset:**
- General / Menu: `Open Sans 10.5pt`
- Fixed width: `Source Code Pro 10pt`
- Toolbar: `Open Sans 10pt`
- Small: `Open Sans 9pt`
- Window title: `Open Sans Semibold 10.5pt`

---

## Layers Included (Both Light & Dark)

1. **Color Schemes** (`color-scheme/NaturalDyes{Light,Dark}.colors`)
2. **KWin QML Window Decoration** (`window-decoration/kwin_decoration_natural_dyes/`)
   - Dynamically reads `[WM]` colors so one decoration serves both Light & Dark.
   - Two-zone natural-dye titlebar with a deeper right zone and **optional** Sophora gold bottom inlay hairline (off by default).
   - **Low-profile Plastik/Washi caption buttons** blended flush into the titlebar with warm Sophora hover rim, Sappan crimson close hover, and subtle recessed pressed state.
   - **Dancheong multi-color banded separators** (*Window Decorations → Configure*): **Sub-Vertical Silk Ribbons (`색동`)** *(default, Balanced Natural Dyes palette)*, **Sweeping Ribbon Arcs**, **Stepped Chevron & Pearl Scallops**, or **None**.
3. **Kvantum 1.1.6 Widget Styles** (`kvantum/NaturalDyes{Light,Dark}/`)
   - `NaturalDyesLight` derived from `KvOxygen`; `NaturalDyesDark` derived from `KvDark`.
   - `16px` non-overlay arrow scrollbars with 3×3 embossed grip dots, `5px` horizontal input padding, attached active tabs, `14px` progress bars, and `21`-element Sophora-edged tooltips.
4. **Plasma 6.8 Desktop Styles** (`plasma-desktoptheme/NaturalDyes{Light,Dark}/`)
   - `23` SVGs per variant covering panels (solid/opaque/translucent), dialogs, desktop cards, tooltips, plasmoid headings, 6-state × 4-edge task buttons, buttons, viewitems, tabs, frames, lineedits, bar meters, and circular slider knobs.
5. **Global Themes & Login Splash Screens** (`look-and-feel/org.naturaldyes.{light,dark}.desktop/`)
   - Changsal & 6-dye medallion SVG, smooth gradient splash with Plasma 6.8 stage contract, `defaults` configuration, and rendered `preview.png` (`640×360`) / `fullscreenpreview.jpg` (`1344×756`) picker thumbnails.
6. **Landscape Wallpapers** (`wallpaper/`) — exported at `1344×756`, Lanczos-upscaled `3840×2160` (4K), and `640×360` thumbnails:
   - `NaturalDyesDark` *(default Dark)* — *Twilight Bukhansan & Giwa Eaves*
   - `NaturalDyesLight` *(default Light)* — *Morning Bukhansan & Giwa Eaves* (daylight twin of Dark default)
   - `NaturalDyesLightPeaks` *(Light alternate)* — *Sunlit Hanji & Morning Peaks*
7. **GTK 3 & GTK 4 / Libadwaita CSS Overrides** (`gtk/gtk-{3,4}.0/natural-dyes-{light,dark}.css`)
8. **Chrome / Chromium Browser Themes** (`chrome-theme/natural-dyes-{light,dark}/`)
   - Manifest V3 unpacked themes featuring smooth Indigo (active) / Sappan (inactive) tab-strip frames and clean Hanji Paper (Light) / Hanok Walnut (Dark) New Tab Pages, designed to pair with KWin's Dancheong system titlebar.

---

## Repository Structure

```text
natural-dyes-kde-theme/
├── palette.json                                   # Single source of truth (Light & Dark)
├── color-scheme/
│   ├── NaturalDyesLight.colors
│   └── NaturalDyesDark.colors
├── window-decoration/
│   └── kwin_decoration_natural_dyes/              # KWin/Decoration QML package
├── kvantum/
│   ├── NaturalDyesLight/                          # Generated from KvOxygen
│   └── NaturalDyesDark/                           # Generated from KvDark
├── plasma-desktoptheme/
│   ├── NaturalDyesLight/                          # Generated (23 SVGs)
│   └── NaturalDyesDark/                           # Generated (23 SVGs)
├── look-and-feel/
│   ├── org.naturaldyes.light.desktop/             # Global Theme + Splash
│   └── org.naturaldyes.dark.desktop/              # Global Theme + Splash
├── wallpaper/
│   ├── NaturalDyesDark/                           # Dark default (Bukhansan Twilight)
│   ├── NaturalDyesLight/                          # Light default (Bukhansan Morning Eaves)
│   └── NaturalDyesLightPeaks/                     # Light alternate (Hanji Morning Peaks)
├── gtk/
│   ├── gtk-3.0/natural-dyes-{light,dark}.css
│   └── gtk-4.0/natural-dyes-{light,dark}.css
├── chrome-theme/
│   ├── natural-dyes-light/                        # Unpacked MV3 Chrome theme (Light)
│   └── natural-dyes-dark/                         # Unpacked MV3 Chrome theme (Dark)
├── docs/
│   └── palette-prototype.html                     # Interactive palette prototype workbench
└── scripts/
    ├── build_color_schemes.py
    ├── build_kvantum.py
    ├── build_plasma_theme.py
    ├── build_gtk_css.py
    ├── build_chrome_theme.py
    ├── build_previews.py
    └── install.sh
```

---

## Usage

### Regenerate all assets from `palette.json`
```bash
python3 scripts/build_color_schemes.py
python3 scripts/build_kvantum.py
python3 scripts/build_plasma_theme.py
python3 scripts/build_gtk_css.py
python3 scripts/build_chrome_theme.py
python3 scripts/build_previews.py
```

### Install both Light & Dark layers (without changing your active desktop)
```bash
./scripts/install.sh
```

### Apply immediately
```bash
./scripts/install.sh --apply-dark    # Natural Dyes Dark (Hanok Walnut)
./scripts/install.sh --apply-light   # Natural Dyes Light (Hanok Granite & Hanji)
```

### Preview in Kvantum Preview
```bash
./scripts/install.sh --preview-dark
./scripts/install.sh --preview-light
```

### Install Chrome / Chromium Theme
1. Open `chrome://extensions` and enable **Developer mode** (top right).
2. Click **Load unpacked** and select `chrome-theme/natural-dyes-light/` or `chrome-theme/natural-dyes-dark/`.
3. Enable **Settings → Appearance → Use system title bar and borders** so Chrome pairs directly with KWin's Dancheong titlebar and caption buttons.

### Uninstall
```bash
./scripts/install.sh --uninstall
```
Removes all Natural Dyes files, Plasma SVG caches, and only the `/* natural-dyes */` `@import` lines from GTK `gtk.css` (preserving any other custom CSS).
