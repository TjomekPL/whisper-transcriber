# Whisper Transcriber - Windows

The whole app is a single file: `whisper_transcriber.py`.

**New here? Just open `START_HERE.txt` for the two-step version.**

## 0. Requirements

Install Python from https://www.python.org/downloads/ (version 3.10+).
IMPORTANT: during installation, check the box "Add python.exe to PATH".

(`install.bat` will open this page for you automatically if it can't
find Python.)

## 1. Unzip

Unzip this folder somewhere permanent, e.g. `C:\Programs\WhisperTranscriber`
(not in Downloads).

## 2. Install (one step)

Double-click **install.bat**.

That's it. The script:
- creates a local virtual environment (`venv`) and installs PyQt6 + faster-whisper,
- creates a "Whisper Transcriber" shortcut on your desktop (runs without
  a console window, via `pythonw.exe`),
- if it detects an older/different version already installed, removes
  the old environment first and installs cleanly.

You can run `install.bat` again any time (e.g. after replacing
`whisper_transcriber.py` with a newer version) - it checks whether
`requirements.txt` changed and whether the packages actually still
import correctly, so it skips reinstalling anything unnecessary.

If Windows shows "Windows protected your PC" (SmartScreen) when you run
a `.bat`/`.ps1` script - click "More info" -> "Run anyway". This is a
normal warning for unsigned scripts, not a virus.

## 3. Run

- Desktop icon "Whisper Transcriber", or
- double-click **run.bat**

(`create_shortcut.ps1` can be re-run on its own if you ever need to
recreate just the shortcut, without the full installer.)

## Features

- multi-file queue - drag and drop several files at once,
- English and Polish interface (switch anytime, top of the window),
- model selection (tiny/base/small/medium/large-v3),
- device selection: Auto / CPU / GPU (CUDA),
- real progress, size and speed while the model downloads,
- progress bar, percent, ETA and speed while transcribing,
- pause/resume during transcription,
- output saved as TXT and SRT (default folder: Desktop),
- prevents sleep/hibernation while running (`SetThreadExecutionState`,
  built into Windows, nothing extra to install),
- link to the project's GitHub page in the app.

## Notes

- The first run with a given model downloads it from the internet;
  after that it's cached and reused.
- The `large-v3` model will be slow without an NVIDIA GPU - `base` or
  `small` are a good starting point.
- GPU support tries CUDA automatically in "Auto" mode; if you don't
  have an NVIDIA GPU/CUDA set up, it silently falls back to CPU.
- If antivirus/Windows Defender flags `pythonw.exe` on first run, add
  an exception for the program folder.
