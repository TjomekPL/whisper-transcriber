# Transkrypcja Whisper v0.2 - Windows

Cały program to jeden plik: `transkrypcja_whisper.py`.

## 0. Wymagania

Zainstaluj Pythona z https://www.python.org/downloads/ (wersja 3.10+).
WAŻNE: podczas instalacji zaznacz na dole okna checkbox
"Add python.exe to PATH".

## 1. Rozpakuj

Rozpakuj ten folder w stałe miejsce, np. `C:\Programy\TranskrypcjaWhisper`
(nie w Pobranych/Downloads).

## 2. Instalacja (jeden krok)

Kliknij dwukrotnie: **zainstaluj.bat**

To wystarczy. Skrypt:
- tworzy lokalne środowisko wirtualne (`venv`) i instaluje w nim PyQt6 + faster-whisper,
- tworzy skrót "Transkrypcja Whisper" na pulpicie (uruchamiany bez okna
  konsoli, przez `pythonw.exe`),
- jeśli wykryje starszą/inną wersję już zainstalowaną - najpierw usuwa
  stare środowisko i instaluje na czysto.

Możesz uruchamiać `zainstaluj.bat` wielokrotnie (np. po podmianie
`transkrypcja_whisper.py` na nowszą wersję) - jeśli plik `VERSION` się
nie zmienił, skrypt nie reinstaluje bibliotek od nowa.

Jeśli Windows pokaże "Windows chronił Twój komputer" (SmartScreen) przy
skrypcie .bat/.ps1 - kliknij "Więcej informacji" -> "Uruchom mimo to".
To zwykłe ostrzeżenie dla niepodpisanych skryptów, nie wirus.

## 3. Uruchamianie

- Ikona na pulpicie "Transkrypcja Whisper", albo
- dwuklik na **uruchom.bat**

(`utworz_skrot.bat` też został, gdybyś chciał odtworzyć sam skrót bez
przechodzenia przez cały instalator ponownie.)

## Co robi program

- okno, przeciągnij i upuść plików (można wiele naraz) + kolejka,
- wybór modelu Whisper (tiny/base/small/medium/large-v3),
- Start / Anuluj (całej kolejki),
- pasek postępu, procent, ETA, prędkość, licznik "plik X z Y",
- log transkrypcji na żywo,
- zapis wyniku do TXT i SRT (domyślnie na Pulpicie, można zmienić),
- blokada usypiania/hibernacji komputera na czas pracy
  (`SetThreadExecutionState`, wbudowane w Windows).

## Uwagi

- Pierwsze uruchomienie z danym modelem pobierze go z internetu.
- Model `large-v3` będzie wolny bez karty GPU (CUDA) - na start polecam
  `base` lub `small`.
- Jeśli antywirus/Windows Defender zablokuje pythonw.exe przy pierwszym
  starcie - dodaj wyjątek dla folderu programu.
