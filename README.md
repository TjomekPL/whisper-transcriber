# Transkrypcja Whisper

Prosta aplikacja desktopowa (PyQt6) do transkrypcji audio/wideo modelem
Whisper (przez `faster-whisper`), z kolejkowaniem wielu plików, zapisem
do TXT i SRT oraz blokadą usypiania komputera na czas pracy.

Dostępne dwie wersje, każda w osobnym folderze:

- [`linux/`](./linux) - Linux (testowane na Debian/KDE Plasma)
- [`windows/`](./windows) - Windows

Obie wersje to ten sam program (`transkrypcja_whisper.py`), różnią się
tylko skryptami instalacyjnymi dopasowanymi do systemu.

## Szybki start

**Linux:**
```bash
cd linux
bash zainstaluj.sh
```

**Windows:**

Wejdź do folderu `windows`, kliknij dwukrotnie `zainstaluj.bat`.

Pełne instrukcje (wymagania, ikona na pulpicie, rozwiązywanie problemów)
są w README wewnątrz każdego folderu.

## Funkcje

- kolejkowanie wielu plików naraz,
- wybór modelu Whisper (tiny/base/small/medium/large-v3),
- pasek postępu, procent, ETA, prędkość,
- zapis TXT i SRT (domyślnie na Pulpicie),
- blokada usypiania/hibernacji komputera na czas transkrypcji.

## Wersja

Aktualna wersja: 0.2
