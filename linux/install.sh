#!/usr/bin/env bash
# One-shot installer: creates the venv, installs dependencies, adds a
# desktop icon (KDE / freedesktop menu).
#
# Reinstall is skipped automatically when everything is already in
# place: it compares a hash of requirements.txt against what was last
# installed, and does a real import check of the key packages - not a
# manually bumped version number. If requirements.txt hasn't changed
# and the packages import fine, nothing is re-downloaded.
#
# Usage: bash install.sh

set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

VERSION="$(cat "$DIR/VERSION" 2>/dev/null || echo "0.0")"
echo "Whisper Transcriber installer v$VERSION"
echo

VENV_DIR="$DIR/venv"
HASH_MARKER="$VENV_DIR/.requirements_hash"
CURRENT_HASH="$(sha256sum "$DIR/requirements.txt" | awk '{print $1}')"

NEEDS_INSTALL=1

if [ -d "$VENV_DIR" ] && [ -x "$VENV_DIR/bin/python3" ] && [ -f "$HASH_MARKER" ]; then
    OLD_HASH="$(cat "$HASH_MARKER" 2>/dev/null || echo "")"
    if [ "$OLD_HASH" = "$CURRENT_HASH" ]; then
        if "$VENV_DIR/bin/python3" -c "from PyQt6.QtWidgets import QApplication; from faster_whisper import WhisperModel; import huggingface_hub, requests" 2>/dev/null; then
            NEEDS_INSTALL=0
        fi
    fi
fi

if [ "$NEEDS_INSTALL" -eq 0 ]; then
    echo "Dependencies are already up to date - skipping reinstall."
else
    if [ -d "$VENV_DIR" ]; then
        echo "Existing environment is outdated or incomplete - reinstalling..."
        rm -rf "$VENV_DIR"
    fi

    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"

    source "$VENV_DIR/bin/activate"
    echo "Installing dependencies (PyQt6, faster-whisper, huggingface_hub, requests)..."
    pip install -q -r requirements.txt
    deactivate

    echo "$CURRENT_HASH" > "$HASH_MARKER"
    echo "Dependencies installed."
fi
echo

rm -rf "$DIR/__pycache__"

OLD_DESKTOP_FILE="$HOME/.local/share/applications/whisper-transcriber.desktop"
[ -f "$OLD_DESKTOP_FILE" ] && rm -f "$OLD_DESKTOP_FILE"

# --- desktop icon / application menu entry ---
DESKTOP_DIR="$HOME/.local/share/applications"
DESKTOP_FILE="$DESKTOP_DIR/whisper-transcriber.desktop"
mkdir -p "$DESKTOP_DIR"

cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Whisper Transcriber
Comment=Audio/video transcription (Whisper) - TXT/SRT
Exec=$VENV_DIR/bin/python3 $DIR/whisper_transcriber.py
Icon=$DIR/icon.png
Terminal=false
Categories=AudioVideo;Audio;Utility;
EOF

chmod +x "$DESKTOP_FILE"
chmod +x "$DIR/whisper_transcriber.py"

echo "Done. 'Whisper Transcriber' is available in your application menu."
echo
echo "To also get an icon on your desktop:"
echo "  cp \"$DESKTOP_FILE\" ~/Desktop/    (or ~/Pulpit/ on Polish-localized systems)"
