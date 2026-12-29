#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

DATA_HOME="${XDG_DATA_HOME:-${HOME}/.local/share}"
CONFIG_HOME="${XDG_CONFIG_HOME:-${HOME}/.config}"
CACHE_DIR="${XDG_CACHE_HOME:-${HOME}/.cache}"

DECO_ID="kwin_decoration_natural_dyes"
DECO_SRC="${REPO_ROOT}/window-decoration/${DECO_ID}"
DECO_DST="${DATA_HOME}/kwin/decorations/${DECO_ID}"

GTK3_DIR="${CONFIG_HOME}/gtk-3.0"
GTK4_DIR="${CONFIG_HOME}/gtk-4.0"
GTK_MARKER="natural-dyes"

usage() {
    cat <<'EOF'
Usage: ./scripts/install.sh [OPTION]

Install the Natural Dyes KDE Plasma 6 theme suite (both Light and Dark variants)
into user directories (no root required).

Options:
  (no args)        Install all layers for both Natural Dyes Light and Dark
                   (Color Schemes, KWin Decoration, Kvantum, Plasma Style,
                   Global Themes + Splash Screens, and GTK 3/4 CSS files)
  --apply-dark     Install and apply Natural Dyes Dark (Hanok Walnut)
  --apply          Alias for --apply-dark
  --apply-light    Install and apply Natural Dyes Light (Hanok Granite & Hanji)
  --preview-dark   Install and open kvantumpreview on NaturalDyesDark
  --preview-light  Install and open kvantumpreview on NaturalDyesLight
  --uninstall      Remove all Natural Dyes files, SVG caches, and GTK @imports
  -h, --help       Show this help message
EOF
}

link_gtk_variant() {
    local dir="$1"
    local css_file="$2"
    mkdir -p "${dir}"
    install -m 0644 "${REPO_ROOT}/gtk/$(basename "${dir}")/natural-dyes-light.css" "${dir}/natural-dyes-light.css"
    install -m 0644 "${REPO_ROOT}/gtk/$(basename "${dir}")/natural-dyes-dark.css" "${dir}/natural-dyes-dark.css"

    local gtk_css="${dir}/gtk.css"
    if [[ -f "${gtk_css}" ]]; then
        if grep -Fq "washi-watercolor" "${gtk_css}"; then
            echo "Note: ${gtk_css} still imports washi-watercolor.css (remove via Washi's uninstall if undesired)."
        fi
        local tmp_file
        tmp_file="$(mktemp)"
        grep -Fv "${GTK_MARKER}" "${gtk_css}" > "${tmp_file}" || true
        mv "${tmp_file}" "${gtk_css}"
    fi
    printf "@import '%s'; /* %s */\n" "${css_file}" "${GTK_MARKER}" >> "${gtk_css}"
}

copy_gtk_files_only() {
    local dir="$1"
    mkdir -p "${dir}"
    install -m 0644 "${REPO_ROOT}/gtk/$(basename "${dir}")/natural-dyes-light.css" "${dir}/natural-dyes-light.css"
    install -m 0644 "${REPO_ROOT}/gtk/$(basename "${dir}")/natural-dyes-dark.css" "${dir}/natural-dyes-dark.css"
}

unlink_gtk_css() {
    local dir="$1"
    rm -f "${dir}/natural-dyes-light.css" "${dir}/natural-dyes-dark.css"
    local gtk_css="${dir}/gtk.css"
    if [[ -f "${gtk_css}" ]]; then
        local tmp_file
        tmp_file="$(mktemp)"
        grep -Fv "${GTK_MARKER}" "${gtk_css}" > "${tmp_file}" || true
        mv "${tmp_file}" "${gtk_css}"
        if [[ ! -s "${gtk_css}" ]]; then
            rm -f "${gtk_css}"
        fi
    fi
}

ensure_generated() {
    if [[ ! -f "${REPO_ROOT}/color-scheme/NaturalDyesDark.colors" || ! -f "${REPO_ROOT}/color-scheme/NaturalDyesLight.colors" ]]; then
        echo "Color schemes missing; running scripts/build_color_schemes.py..."
        python3 "${REPO_ROOT}/scripts/build_color_schemes.py"
    fi
    if [[ ! -f "${REPO_ROOT}/kvantum/NaturalDyesDark/NaturalDyesDark.svg" || ! -f "${REPO_ROOT}/kvantum/NaturalDyesLight/NaturalDyesLight.svg" ]]; then
        echo "Kvantum assets missing; running scripts/build_kvantum.py..."
        python3 "${REPO_ROOT}/scripts/build_kvantum.py"
    fi
    if [[ ! -f "${REPO_ROOT}/plasma-desktoptheme/NaturalDyesDark/metadata.json" || ! -f "${REPO_ROOT}/plasma-desktoptheme/NaturalDyesLight/metadata.json" ]]; then
        echo "Plasma Desktop Style assets missing; running scripts/build_plasma_theme.py..."
        python3 "${REPO_ROOT}/scripts/build_plasma_theme.py"
    fi
    if [[ ! -f "${REPO_ROOT}/gtk/gtk-3.0/natural-dyes-dark.css" || ! -f "${REPO_ROOT}/gtk/gtk-4.0/natural-dyes-light.css" ]]; then
        echo "GTK CSS assets missing; running scripts/build_gtk_css.py..."
        python3 "${REPO_ROOT}/scripts/build_gtk_css.py"
    fi
}

install_files() {
    ensure_generated

    echo "Installing Color Schemes (Light & Dark)..."
    mkdir -p "${DATA_HOME}/color-schemes"
    install -m 0644 "${REPO_ROOT}/color-scheme/NaturalDyesLight.colors" "${DATA_HOME}/color-schemes/NaturalDyesLight.colors"
    install -m 0644 "${REPO_ROOT}/color-scheme/NaturalDyesDark.colors" "${DATA_HOME}/color-schemes/NaturalDyesDark.colors"

    echo "Installing KWin QML Window Decoration -> ${DECO_DST}"
    mkdir -p "$(dirname "${DECO_DST}")"
    rm -rf "${DECO_DST}"
    cp -r "${DECO_SRC}" "${DECO_DST}"

    for variant in NaturalDyesLight NaturalDyesDark; do
        echo "Installing Kvantum Theme -> ${CONFIG_HOME}/Kvantum/${variant}"
        mkdir -p "${CONFIG_HOME}/Kvantum"
        rm -rf "${CONFIG_HOME}/Kvantum/${variant}"
        cp -r "${REPO_ROOT}/kvantum/${variant}" "${CONFIG_HOME}/Kvantum/${variant}"

        echo "Installing Plasma Desktop Style -> ${DATA_HOME}/plasma/desktoptheme/${variant}"
        mkdir -p "${DATA_HOME}/plasma/desktoptheme"
        rm -rf "${DATA_HOME}/plasma/desktoptheme/${variant}"
        cp -r "${REPO_ROOT}/plasma-desktoptheme/${variant}" "${DATA_HOME}/plasma/desktoptheme/${variant}"
    done

    for laf in org.naturaldyes.light.desktop org.naturaldyes.dark.desktop; do
        echo "Installing Global Theme -> ${DATA_HOME}/plasma/look-and-feel/${laf}"
        mkdir -p "${DATA_HOME}/plasma/look-and-feel"
        rm -rf "${DATA_HOME}/plasma/look-and-feel/${laf}"
        cp -r "${REPO_ROOT}/look-and-feel/${laf}" "${DATA_HOME}/plasma/look-and-feel/${laf}"
    done

    rm -rf "${DATA_HOME}/wallpapers/NaturalDyesLightEaves"
    for wp in NaturalDyesDark NaturalDyesLight NaturalDyesLightPeaks; do
        echo "Installing Wallpaper -> ${DATA_HOME}/wallpapers/${wp}"
        mkdir -p "${DATA_HOME}/wallpapers"
        rm -rf "${DATA_HOME}/wallpapers/${wp}"
        cp -r "${REPO_ROOT}/wallpaper/${wp}" "${DATA_HOME}/wallpapers/${wp}"
    done

    echo "Installing GTK 3 & GTK 4 CSS files..."
    copy_gtk_files_only "${GTK3_DIR}"
    copy_gtk_files_only "${GTK4_DIR}"

    echo "Clearing cached Plasma SVGs for NaturalDyes..."
    rm -f "${CACHE_DIR}"/plasma_theme_NaturalDyes*.kcache

    echo "Done. Installed Natural Dyes (Light & Dark)."
}

apply_variant() {
    local variant="$1"      # NaturalDyesDark or NaturalDyesLight
    local laf="$2"          # org.naturaldyes.dark.desktop or org.naturaldyes.light.desktop
    local gtk_css="$3"      # natural-dyes-dark.css or natural-dyes-light.css
    local icon_theme="$4"   # Gruvbox-Plus-Dark or Gruvbox-Plus-Light

    install_files

    echo "Activating GTK 3 & GTK 4 CSS -> ${gtk_css}"
    link_gtk_variant "${GTK3_DIR}" "${gtk_css}"
    link_gtk_variant "${GTK4_DIR}" "${gtk_css}"

    echo "Applying Color Scheme: ${variant}"
    if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
        plasma-apply-colorscheme "${variant}" || true
    fi

    echo "Applying Plasma Desktop Style: ${variant}"
    if command -v plasma-apply-desktoptheme >/dev/null 2>&1; then
        plasma-apply-desktoptheme "${variant}" || true
    fi

    echo "Applying Kvantum Widget Style: ${variant}"
    if command -v kvantummanager >/dev/null 2>&1; then
        kvantummanager --set "${variant}" || true
    fi

    if command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle kvantum

        echo "Applying Open Sans / Source Code Pro font preset..."
        kwriteconfig6 --file kdeglobals --group General --key font "Open Sans,10.5,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group General --key fixed "Source Code Pro,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group General --key smallestReadableFont "Open Sans,9,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group General --key toolBarFont "Open Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group General --key menuFont "Open Sans,10.5,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group WM --key activeFont "Open Sans,10.5,-1,5,600,0,0,0,0,0,0,0,0,0,0,1,Semibold"

        echo "Applying KWin Window Decoration: ${DECO_ID}"
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "${DECO_ID}"

        echo "Applying Splash Screen: ${laf}"
        kwriteconfig6 --file ksplashrc --group KSplash --key Theme "${laf}"

        if [[ -d "${DATA_HOME}/icons/${icon_theme}" || -d "/usr/share/icons/${icon_theme}" ]]; then
            echo "Applying Icon Theme: ${icon_theme}"
            kwriteconfig6 --file kdeglobals --group Icons --key Theme "${icon_theme}"
        else
            echo "Note: ${icon_theme} is not installed; keeping current icon theme."
        fi
    fi

    if command -v plasma-apply-wallpaperimage >/dev/null 2>&1 && [[ -f "${DATA_HOME}/wallpapers/${variant}/contents/images/3840x2160.png" ]]; then
        echo "Applying Wallpaper: ${variant}"
        plasma-apply-wallpaperimage "${DATA_HOME}/wallpapers/${variant}/contents/images/3840x2160.png" || true
    fi

    if command -v qdbus6 >/dev/null 2>&1 && [[ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ]]; then
        echo "Reloading KWin..."
        qdbus6 org.kde.KWin /KWin reconfigure || true
    else
        echo "Note: Run 'qdbus6 org.kde.KWin /KWin reconfigure' inside your Plasma session to reload window borders."
    fi

    echo "Applied ${variant}! Restart open Qt/GTK apps to pick up all updated styles."
}

preview_variant() {
    local variant="$1"
    install_files
    if command -v kvantummanager >/dev/null 2>&1; then
        kvantummanager --set "${variant}" || true
    fi
    if command -v kvantumpreview >/dev/null 2>&1; then
        exec kvantumpreview
    else
        echo "kvantumpreview not found." >&2
        exit 1
    fi
}

uninstall_files() {
    echo "Removing Natural Dyes files..."
    rm -f "${DATA_HOME}/color-schemes/NaturalDyesLight.colors" "${DATA_HOME}/color-schemes/NaturalDyesDark.colors"
    rm -rf "${DECO_DST}"
    rm -rf "${CONFIG_HOME}/Kvantum/NaturalDyesLight" "${CONFIG_HOME}/Kvantum/NaturalDyesDark"
    rm -rf "${DATA_HOME}/plasma/desktoptheme/NaturalDyesLight" "${DATA_HOME}/plasma/desktoptheme/NaturalDyesDark"
    rm -rf "${DATA_HOME}/plasma/look-and-feel/org.naturaldyes.light.desktop" "${DATA_HOME}/plasma/look-and-feel/org.naturaldyes.dark.desktop"
    rm -rf "${DATA_HOME}/wallpapers/NaturalDyesDark" "${DATA_HOME}/wallpapers/NaturalDyesLight" "${DATA_HOME}/wallpapers/NaturalDyesLightPeaks" "${DATA_HOME}/wallpapers/NaturalDyesLightEaves"
    unlink_gtk_css "${GTK3_DIR}"
    unlink_gtk_css "${GTK4_DIR}"
    rm -f "${CACHE_DIR}"/plasma_theme_NaturalDyes*.kcache
    echo "Uninstalled Natural Dyes. Switch back to Breeze or Washi Watercolor in System Settings if currently active."
}

case "${1:-}" in
    "")
        install_files
        ;;
    --apply|--apply-dark)
        apply_variant "NaturalDyesDark" "org.naturaldyes.dark.desktop" "natural-dyes-dark.css" "Gruvbox-Plus-Dark"
        ;;
    --apply-light)
        apply_variant "NaturalDyesLight" "org.naturaldyes.light.desktop" "natural-dyes-light.css" "Gruvbox-Plus-Light"
        ;;
    --preview-dark)
        preview_variant "NaturalDyesDark"
        ;;
    --preview-light)
        preview_variant "NaturalDyesLight"
        ;;
    --uninstall)
        uninstall_files
        ;;
    -h|--help)
        usage
        ;;
    *)
        echo "Unknown option: $1" >&2
        usage >&2
        exit 1
        ;;
esac
