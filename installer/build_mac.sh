#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
#  SampleBetter — macOS build pipeline
#  Produces: SampleBetter.app  +  SampleBetter_2.0.0.dmg
#
#  Prerequisites:
#    pip3 install PySide6 librosa numpy scipy soundfile sounddevice pyinstaller
#    brew install create-dmg   (for custom DMG packaging)
#
#  Run from the installer/ folder:
#    chmod +x build_mac.sh && ./build_mac.sh
# ─────────────────────────────────────────────────────────────────────────────

set -e  # exit on any error

APP_NAME="SampleBetter"
APP_VERSION="2.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
APP_DIR="$PROJECT_DIR/src"
ASSETS_DIR="$PROJECT_DIR/assets"
DIST_DIR="$APP_DIR/dist"
OUTPUT_DIR="$SCRIPT_DIR/Output"
ICON_SRC="$ASSETS_DIR/logo_icon.png"
ICON_ICNS="$APP_DIR/samplebetter_icon.icns"

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║   SampleBetter  —  macOS Build           ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# ── Step 0: Generate .icns from PNG ──────────────────────────────────────────
echo "[0/3] Generating app icon (.icns)..."
if [ ! -f "$ICON_SRC" ]; then
    echo "ERROR: Icon source not found at $ICON_SRC"
    exit 1
fi

ICONSET_DIR="$(mktemp -d)/SampleBetter.iconset"
mkdir -p "$ICONSET_DIR"

# Generate all required icon sizes
for SIZE in 16 32 64 128 256 512; do
    sips -z $SIZE $SIZE "$ICON_SRC" --out "$ICONSET_DIR/icon_${SIZE}x${SIZE}.png" > /dev/null
    DOUBLE=$((SIZE * 2))
    sips -z $DOUBLE $DOUBLE "$ICON_SRC" --out "$ICONSET_DIR/icon_${SIZE}x${SIZE}@2x.png" > /dev/null
done

iconutil -c icns "$ICONSET_DIR" -o "$ICON_ICNS"
rm -rf "$(dirname "$ICONSET_DIR")"
echo "[0/3] Icon generated: $ICON_ICNS"
echo ""

# ── Step 1: PyInstaller ───────────────────────────────────────────────────
echo "[1/3] Building .app with PyInstaller..."
cd "$APP_DIR"

pyinstaller --noconfirm SampleBetter_mac.spec

echo "[1/3] PyInstaller done."
echo ""

# ── Step 2: Code signing (optional but recommended) ───────────────────────
# Uncomment and set APPLE_ID / TEAM_ID when you have an Apple Developer account
# echo "[2/3] Code signing..."
# codesign --deep --force --verify --verbose \
#   --sign "Developer ID Application: SampleBetter (TEAM_ID)" \
#   --options runtime \
#   "$DIST_DIR/$APP_NAME.app"
#
# xcrun notarytool submit "$DIST_DIR/$APP_NAME.app" \
#   --apple-id "$APPLE_ID" \
#   --password "$APP_SPECIFIC_PASSWORD" \
#   --team-id "$TEAM_ID" \
#   --wait
#
# xcrun stapler staple "$DIST_DIR/$APP_NAME.app"
echo "[2/3] Code signing skipped (add Apple Developer credentials to enable)."
echo ""

# ── Step 3: Package into DMG ─────────────────────────────────────────────
echo "[3/3] Creating DMG..."
mkdir -p "$OUTPUT_DIR"
DMG_NAME="${APP_NAME}_${APP_VERSION}.dmg"
DMG_BACKGROUND="$ASSETS_DIR/dmg_background.png"

if command -v create-dmg &> /dev/null; then
    CREATE_DMG_ARGS=(
        --volname "$APP_NAME"
        --volicon "$ICON_ICNS"
        --window-pos 200 120
        --window-size 600 400
        --icon-size 100
        --icon "${APP_NAME}.app" 175 190
        --hide-extension "${APP_NAME}.app"
        --app-drop-link 425 190
    )
    if [ -f "$DMG_BACKGROUND" ]; then
        CREATE_DMG_ARGS+=(--background "$DMG_BACKGROUND")
    fi
    CREATE_DMG_ARGS+=("$OUTPUT_DIR/$DMG_NAME" "$DIST_DIR/${APP_NAME}.app")

    create-dmg "${CREATE_DMG_ARGS[@]}"
else
    # Fallback: plain hdiutil DMG without custom background
    echo "  create-dmg not found — using hdiutil fallback (no custom background)"
    echo "  Install with: brew install create-dmg"
    hdiutil create -volname "$APP_NAME" \
      -srcfolder "$DIST_DIR/${APP_NAME}.app" \
      -ov -format UDZO \
      "$OUTPUT_DIR/$DMG_NAME"
fi

echo ""
echo "Build complete!"
echo ""
echo "  App    : $DIST_DIR/${APP_NAME}.app"
echo "  DMG    : $OUTPUT_DIR/$DMG_NAME"
echo ""
echo "Next steps:"
echo "  - Test on a clean macOS machine (Intel + Apple Silicon if possible)"
echo "  - Verify: app launches, audio capture works, detection accurate"
echo "  - Add Apple Developer code signing + notarization for Gatekeeper"
echo "  - Upload DMG to Gumroad as a separate Mac download"
echo ""
