#!/usr/bin/env bash
# Jeden skrypt: instaluje zaleznosci (venv) i dodaje ikone w menu KDE.
# Jesli wykryje stara/inna wersje juz zainstalowana (inny numer w VERSION),
# usuwa stare srodowisko i stary skrot, i instaluje od nowa.
#
# Uzycie: bash zainstaluj.sh

set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

CURRENT_VERSION="$(cat "$DIR/VERSION" 2>/dev/null || echo "0.0")"
VENV_DIR="$DIR/venv"
VERSION_MARKER="$VENV_DIR/.installed_version"

echo "Instalator Transkrypcja Whisper v$CURRENT_VERSION"
echo

# --- sprzatanie starej instalacji, jesli wersja sie nie zgadza ---
if [ -d "$VENV_DIR" ]; then
    OLD_VERSION="$(cat "$VERSION_MARKER" 2>/dev/null || echo "")"
    if [ "$OLD_VERSION" != "$CURRENT_VERSION" ]; then
        echo "Wykryto starsze/inne srodowisko (wersja: ${OLD_VERSION:-nieznana})."
        echo "Usuwam stare srodowisko wirtualne i instaluje od nowa..."
        rm -rf "$VENV_DIR"
    fi
fi

rm -rf "$DIR/__pycache__"

# usun stary skrot z menu, jesli istnieje (zostanie odtworzony ponizej)
OLD_DESKTOP_FILE="$HOME/.local/share/applications/transkrypcja-whisper.desktop"
[ -f "$OLD_DESKTOP_FILE" ] && rm -f "$OLD_DESKTOP_FILE"

# --- instalacja zaleznosci ---
if [ ! -d "$VENV_DIR" ]; then
    echo "Tworze srodowisko wirtualne..."
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"
echo "Instaluje zaleznosci (PyQt6, faster-whisper)..."
pip install --upgrade pip -q
pip install -r requirements.txt
echo "$CURRENT_VERSION" > "$VERSION_MARKER"
deactivate

echo "Zaleznosci zainstalowane."
echo

# --- skrot w menu aplikacji (KDE / freedesktop) ---
DESKTOP_DIR="$HOME/.local/share/applications"
DESKTOP_FILE="$DESKTOP_DIR/transkrypcja-whisper.desktop"
mkdir -p "$DESKTOP_DIR"

cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Transkrypcja Whisper
Comment=Transkrypcja audio/wideo (Whisper) - TXT/SRT
Exec=$VENV_DIR/bin/python3 $DIR/transkrypcja_whisper.py
Icon=audio-input-microphone
Terminal=false
Categories=AudioVideo;Audio;Utility;
EOF

chmod +x "$DESKTOP_FILE"
chmod +x "$DIR/transkrypcja_whisper.py"

echo "Gotowe. Aplikacja 'Transkrypcja Whisper' jest dostepna w menu KDE."
echo
echo "Zeby miec ikone tez na pulpicie:"
echo "  cp \"$DESKTOP_FILE\" ~/Pulpit/    (lub ~/Desktop/, zaleznie od jezyka systemu)"
