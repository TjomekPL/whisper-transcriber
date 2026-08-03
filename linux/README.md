# Transkrypcja Whisper v0.2 - Linux (Debian/KDE)

Cały program to jeden plik: `transkrypcja_whisper.py`.

## Instalacja (jeden krok)

```bash
bash zainstaluj.sh
```

To wystarczy. Skrypt:
- tworzy lokalne środowisko wirtualne (`venv`) i instaluje w nim PyQt6 + faster-whisper,
- dodaje ikonę "Transkrypcja Whisper" do menu aplikacji KDE,
- jeśli wykryje starszą/inną wersję już zainstalowaną (inny numer wersji
  zapisany przy poprzedniej instalacji) - najpierw usuwa stare środowisko
  i stary skrót, i instaluje na czysto.

Możesz uruchamiać `bash zainstaluj.sh` wielokrotnie (np. po podmianie
`transkrypcja_whisper.py` na nowszą wersję) - jeśli plik `VERSION` się
nie zmienił, skrypt nie robi nic zbędnego (nie reinstaluje bibliotek
od nowa za każdym razem).

## Ikona na pulpicie

Skrót w menu aplikacji instaluje się automatycznie. Żeby mieć ikonę
też na pulpicie:

```bash
cp ~/.local/share/applications/transkrypcja-whisper.desktop ~/Pulpit/
```

(albo `~/Desktop/`, zależnie od języka systemu). Może być potrzebne
kliknięcie prawym na ikonę -> "Zezwól na uruchamianie" (Dolphin czasem
oznacza nowe pliki .desktop jako niezaufane przy pierwszym użyciu).

## Uruchamianie ręczne (bez ikony)

```bash
venv/bin/python3 transkrypcja_whisper.py
```

## Co robi program

- okno PyQt6,
- przeciągnij i upuść plików (audio/wideo, można wiele naraz) + kolejka,
- wybór modelu Whisper (tiny/base/small/medium/large-v3),
- Start / Anuluj (całej kolejki),
- pasek postępu, procent, ETA, prędkość, licznik "plik X z Y",
- log transkrypcji na żywo,
- zapis wyniku do TXT i SRT (domyślnie na Pulpicie, można zmienić),
- blokada usypiania/hibernacji komputera na czas pracy (`systemd-inhibit`).

## Uwagi

- Pierwsze uruchomienie z danym modelem pobierze go automatycznie
  (internet wymagany).
- Model `large-v3` jest wolny na CPU - na start polecam `base` lub `small`.
- GPU (CUDA) - w kolejnych wersjach.
