# Whisper Transcriber - Linux

Tested on Debian with KDE Plasma. The whole app is a single file:
`whisper_transcriber.py`.

## Install (one step)

```bash
bash install.sh
```

That's it. The script:
- creates a local virtual environment (`venv`) and installs PyQt6 + faster-whisper,
- adds a "Whisper Transcriber" icon to the KDE application menu,
- if it detects an older/different version already installed, removes
  the old environment and shortcut first and installs cleanly.

You can run `bash install.sh` again any time (e.g. after replacing
`whisper_transcriber.py` with a newer version) - it checks whether
`requirements.txt` changed and whether the packages actually still
import correctly, so it skips reinstalling anything unnecessary.

## Desktop icon

The application menu entry is created automatically. To also get an
icon on your desktop:

```bash
cp ~/.local/share/applications/whisper-transcriber.desktop ~/Desktop/
```

(or `~/Pulpit/` on Polish-localized systems). You may need to right-click
the new icon and choose "Allow launching" - some file managers mark
new `.desktop` files as untrusted the first time.

## Run manually (without the icon)

```bash
venv/bin/python3 whisper_transcriber.py
```

## Features

- multi-file queue - drag and drop several files at once,
- English and Polish interface (switch anytime, top of the window),
- model selection (tiny/base/small/medium/large-v3),
- device selection: Auto / CPU / GPU (CUDA),
- real progress, size and speed while the model downloads,
- progress bar, percent, ETA and speed while transcribing,
- pause/resume during transcription,
- output saved as TXT and SRT (default folder: Desktop),
- prevents sleep/hibernation while running (`systemd-inhibit`),
- link to the project's GitHub page in the app.

## Notes

- The first run with a given model downloads it automatically
  (needs internet); after that it's cached and reused.
- The `large-v3` model is slow on CPU - `base` or `small` are a good
  starting point.
- GPU support tries CUDA automatically in "Auto" mode; if you don't
  have an NVIDIA GPU/CUDA set up, it silently falls back to CPU.
