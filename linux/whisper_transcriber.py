#!/usr/bin/env python3
"""Whisper Transcriber v0.3 - single-file version.

New in v0.3:
- multi-language interface (English default, Polish available),
- GPU (CUDA) support with Auto/CPU/GPU device selection,
- real model download progress (percent, size, speed, ETA),
- pause/resume button during transcription,
- link to the GitHub repository.

Run directly from an icon/file manager (if the file has the execute
permission set) or from a terminal: python3 whisper_transcriber.py
"""

import os
import platform
import subprocess
import sys
import time

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QProgressBar, QTextEdit, QFileDialog, QMessageBox,
    QListWidget,
)

GITHUB_URL = "https://github.com/TjomekPL/whisper-transcriber"

MODELS = ["tiny", "base", "small", "medium", "large-v3"]

MODEL_REPO_MAP = {
    "tiny": "Systran/faster-whisper-tiny",
    "base": "Systran/faster-whisper-base",
    "small": "Systran/faster-whisper-small",
    "medium": "Systran/faster-whisper-medium",
    "large-v3": "Systran/faster-whisper-large-v3",
}

# Same file patterns faster-whisper itself downloads (see
# faster_whisper.utils.download_model) - avoids pulling extra files
# like README.md that aren't needed to run the model.
MODEL_FILE_PATTERNS = [
    "config.json",
    "preprocessor_config.json",
    "model.bin",
    "tokenizer.json",
    "vocabulary.*",
]


# --------------------------------------------------------------------------
# i18n
# --------------------------------------------------------------------------
TRANSLATIONS = {
    "en": {
        "window_title": "Whisper Transcriber v0.3",
        "drop_area_text": "Drag and drop audio/video files here (multiple allowed)\nor click to browse",
        "add_files_btn": "Add files...",
        "remove_selected_btn": "Remove selected",
        "clear_queue_btn": "Clear queue",
        "model_label": "Model:",
        "device_label": "Device:",
        "device_auto": "Auto (recommended)",
        "device_cpu": "CPU",
        "device_gpu": "GPU (CUDA)",
        "ui_language_label": "Language:",
        "github_link": "GitHub",
        "output_label": "Output folder: {path}",
        "output_change_btn": "Change...",
        "start_btn": "Start",
        "pause_btn": "Pause",
        "resume_btn": "Resume",
        "cancel_btn": "Cancel",
        "percent_default": "0%",
        "eta_default": "ETA: --:--",
        "speed_default": "Speed: --",
        "log_label": "Log:",
        "status_pending": "Pending",
        "status_processing": "Processing",
        "status_paused": "Paused",
        "status_done": "Done",
        "status_error": "Error",
        "status_cancelled": "Cancelled",
        "msg_added_to_queue": "Added to queue: {count} file(s).",
        "msg_saved": "Saved: {path}",
        "msg_error_prefix": "ERROR ({file}): {error}",
        "msg_queue_cancelling": "Cancelling queue (will finish the current chunk)...",
        "msg_queue_cancelled": "Queue cancelled.",
        "overall_cancelled": "Cancelled.",
        "overall_all_done": "Entire queue finished.",
        "overall_file_progress": "File {index} of {total}: {name}",
        "phase_downloading_model": "Downloading model ({model})...",
        "phase_transcribing": "Transcribing...",
        "dialog_done_title": "Done",
        "dialog_done_text": "Transcription of the whole queue is complete.",
        "dialog_error_title": "Error",
        "open_files_dialog_title": "Choose audio/video files",
        "media_filter": "Media (*.mp3 *.wav *.m4a *.flac *.ogg *.mp4 *.mkv *.avi *.mov);;All files (*)",
        "output_dialog_title": "Choose output folder",
        "log_checking_model": "Checking model files...",
        "log_model_cached": "Model already downloaded, using local cache.",
        "log_download_fallback": (
            "Could not download with a progress display ({error}). "
            "Falling back to standard (silent) download - this can take "
            "a while on a slow connection, please be patient."
        ),
        "log_loading_model": "Loading model: {model}...",
        "log_model_loaded": "Model loaded. Starting transcription...",
        "log_cancelled": "Cancelled.",
        "error_missing_faster_whisper": (
            "Missing 'faster-whisper' library. Install with: "
            "pip install faster-whisper"
        ),
        "error_gpu_unavailable": (
            "GPU (CUDA) is not available or failed to initialize: {error}. "
            "Try 'Auto' or 'CPU' instead."
        ),
        "downloaded_of_total": "{downloaded} / {total}",
    },
    "pl": {
        "window_title": "Transkrypcja Whisper v0.3",
        "drop_area_text": "Przeciągnij i upuść pliki audio/wideo tutaj (można wiele naraz)\nlub kliknij, aby wybrać",
        "add_files_btn": "Dodaj pliki...",
        "remove_selected_btn": "Usuń zaznaczone",
        "clear_queue_btn": "Wyczyść kolejkę",
        "model_label": "Model:",
        "device_label": "Urządzenie:",
        "device_auto": "Auto (zalecane)",
        "device_cpu": "CPU",
        "device_gpu": "GPU (CUDA)",
        "ui_language_label": "Język:",
        "github_link": "GitHub",
        "output_label": "Folder wyjściowy: {path}",
        "output_change_btn": "Zmień...",
        "start_btn": "Start",
        "pause_btn": "Pauza",
        "resume_btn": "Wznów",
        "cancel_btn": "Anuluj",
        "percent_default": "0%",
        "eta_default": "ETA: --:--",
        "speed_default": "Prędkość: --",
        "log_label": "Log:",
        "status_pending": "Oczekuje",
        "status_processing": "W trakcie",
        "status_paused": "Wstrzymano",
        "status_done": "Gotowe",
        "status_error": "Błąd",
        "status_cancelled": "Anulowano",
        "msg_added_to_queue": "Dodano do kolejki: {count} plik(ów).",
        "msg_saved": "Zapisano: {path}",
        "msg_error_prefix": "BŁĄD ({file}): {error}",
        "msg_queue_cancelling": "Anulowanie kolejki (dokończy bieżący fragment)...",
        "msg_queue_cancelled": "Kolejka anulowana.",
        "overall_cancelled": "Anulowano.",
        "overall_all_done": "Zakończono całą kolejkę.",
        "overall_file_progress": "Plik {index} z {total}: {name}",
        "phase_downloading_model": "Pobieranie modelu ({model})...",
        "phase_transcribing": "Transkrypcja...",
        "dialog_done_title": "Gotowe",
        "dialog_done_text": "Transkrypcja całej kolejki zakończona.",
        "dialog_error_title": "Błąd",
        "open_files_dialog_title": "Wybierz pliki audio/wideo",
        "media_filter": "Media (*.mp3 *.wav *.m4a *.flac *.ogg *.mp4 *.mkv *.avi *.mov);;Wszystkie pliki (*)",
        "output_dialog_title": "Wybierz folder wyjściowy",
        "log_checking_model": "Sprawdzam pliki modelu...",
        "log_model_cached": "Model już pobrany, używam lokalnej kopii.",
        "log_download_fallback": (
            "Nie udało się pobrać z podglądem postępu ({error}). "
            "Przechodzę na standardowe (ciche) pobieranie - przy wolnym "
            "łączu może to chwilę potrwać, proszę o cierpliwość."
        ),
        "log_loading_model": "Ładowanie modelu: {model}...",
        "log_model_loaded": "Model załadowany. Rozpoczynam transkrypcję...",
        "log_cancelled": "Anulowano.",
        "error_missing_faster_whisper": (
            "Brak biblioteki 'faster-whisper'. Zainstaluj: "
            "pip install faster-whisper"
        ),
        "error_gpu_unavailable": (
            "GPU (CUDA) jest niedostępne albo nie udało się go zainicjować: "
            "{error}. Spróbuj 'Auto' albo 'CPU'."
        ),
        "downloaded_of_total": "{downloaded} / {total}",
    },
}


def tr(lang, key, **kwargs):
    table = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    text = table.get(key, TRANSLATIONS["en"].get(key, key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


# --------------------------------------------------------------------------
# Helper: Desktop folder (cross-platform, respects localized xdg-user-dirs
# names, e.g. "Pulpit" instead of "Desktop" on Polish systems)
# --------------------------------------------------------------------------
def get_desktop_dir():
    home = os.path.expanduser("~")
    system = platform.system()

    if system == "Windows":
        # The Desktop folder can be relocated by the user (Properties ->
        # Location, or OneDrive folder redirection). The registry always
        # holds the real, current location - reading it directly is the
        # only reliable way, %USERPROFILE%\Desktop is just the default.
        try:
            import winreg
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as key:
                raw_path, _ = winreg.QueryValueEx(key, "Desktop")
            path = os.path.expandvars(raw_path)
            if path and os.path.isdir(path):
                return path
        except Exception:
            pass

        # fallback if the registry read fails for any reason
        base = os.environ.get("USERPROFILE", home)
        candidate = os.path.join(base, "Desktop")
        return candidate if os.path.isdir(candidate) else home

    try:
        result = subprocess.run(
            ["xdg-user-dir", "DESKTOP"],
            capture_output=True, text=True, timeout=2,
        )
        path = result.stdout.strip()
        if path and os.path.isdir(path):
            return path
    except Exception:
        pass

    for name in ("Desktop", "Pulpit"):
        candidate = os.path.join(home, name)
        if os.path.isdir(candidate):
            return candidate

    return home


def get_cache_dir():
    """Persistent, cross-run cache directory for downloaded models."""
    system = platform.system()
    if system == "Windows":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "WhisperTranscriber", "models")
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
        os.path.expanduser("~"), ".cache"
    )
    return os.path.join(base, "whisper-transcriber", "models")


# --------------------------------------------------------------------------
# Helper: prevent sleep/hibernation while running
# --------------------------------------------------------------------------
class SleepBlocker:
    """Blocks sleep/hibernation while active. If the mechanism is not
    available on the current system, silently does nothing (the app
    keeps working, just without a sleep-blocking guarantee)."""

    def __init__(self):
        self._proc = None

    def start(self):
        system = platform.system()
        if system == "Windows":
            self._start_windows()
        elif system == "Linux":
            self._start_linux()

    def stop(self):
        system = platform.system()
        if system == "Windows":
            self._stop_windows()
        elif system == "Linux":
            self._stop_linux()

    def _start_windows(self):
        try:
            import ctypes
            ES_CONTINUOUS = 0x80000000
            ES_SYSTEM_REQUIRED = 0x00000001
            ES_AWAYMODE_REQUIRED = 0x00000040
            ctypes.windll.kernel32.SetThreadExecutionState(
                ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_AWAYMODE_REQUIRED
            )
        except Exception:
            pass

    def _stop_windows(self):
        try:
            import ctypes
            ES_CONTINUOUS = 0x80000000
            ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
        except Exception:
            pass

    def _start_linux(self):
        try:
            self._proc = subprocess.Popen(
                [
                    "systemd-inhibit",
                    "--what=idle:sleep:handle-lid-switch",
                    "--who=Whisper Transcriber",
                    "--why=Transcription in progress",
                    "--mode=block",
                    "cat",
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            self._proc = None

    def _stop_linux(self):
        if self._proc is not None:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=3)
            except Exception:
                try:
                    self._proc.kill()
                except Exception:
                    pass
            self._proc = None


class DownloadCancelledError(Exception):
    pass


# --------------------------------------------------------------------------
# Worker
# --------------------------------------------------------------------------
class TranscriptionWorker(QThread):
    """Runs transcription of a single audio/video file with Whisper."""

    progress = pyqtSignal(int, str, str, str)  # percent, eta, speed, log_line
    download_progress = pyqtSignal(int, str, str, str, str)  # percent, downloaded, total, speed, eta
    log = pyqtSignal(str)
    finished_ok = pyqtSignal(str, str)  # txt_path, srt_path
    error = pyqtSignal(str)
    cancelled = pyqtSignal()

    def __init__(self, file_path, model_name, output_dir, device_choice="auto", lang="en"):
        super().__init__()
        self.file_path = file_path
        self.model_name = model_name
        self.output_dir = output_dir
        self.device_choice = device_choice
        self.lang = lang
        self._cancel = False
        self._paused = False

    def cancel(self):
        self._cancel = True

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def _t(self, key, **kwargs):
        return tr(self.lang, key, **kwargs)

    def run(self):
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            self.error.emit(self._t("error_missing_faster_whisper"))
            return

        try:
            device, compute_type = self._resolve_device()

            download_root = os.path.join(get_cache_dir(), self.model_name)
            use_custom_root = False
            try:
                self.log.emit(self._t("log_checking_model"))
                self._download_model_with_progress(self.model_name, download_root)
                use_custom_root = True
            except DownloadCancelledError:
                self.log.emit(self._t("log_cancelled"))
                self.cancelled.emit()
                return
            except Exception as e:
                self.log.emit(self._t("log_download_fallback", error=str(e)))
                use_custom_root = False

            self.log.emit(self._t("log_loading_model", model=self.model_name))
            kwargs = {"device": device, "compute_type": compute_type}
            if use_custom_root:
                kwargs["download_root"] = download_root

            try:
                model = WhisperModel(self.model_name, **kwargs)
            except Exception as e:
                if self.device_choice == "gpu":
                    self.error.emit(self._t("error_gpu_unavailable", error=str(e)))
                    return
                raise

            self.log.emit(self._t("log_model_loaded"))

            segments_gen, info = model.transcribe(self.file_path, beam_size=5)
            total_duration = info.duration if info.duration else 0

            segments = []
            start_time = time.time()

            for segment in segments_gen:
                while self._paused and not self._cancel:
                    time.sleep(0.2)

                if self._cancel:
                    self.log.emit(self._t("log_cancelled"))
                    self.cancelled.emit()
                    return

                segments.append(segment)
                elapsed = time.time() - start_time

                if total_duration > 0:
                    processed = segment.end
                    percent = min(100, int((processed / total_duration) * 100))
                    speed = processed / elapsed if elapsed > 0 else 0
                    remaining = max(0, total_duration - processed)
                    eta_sec = remaining / speed if speed > 0 else 0
                    eta_str = self._format_time(eta_sec)
                    speed_str = f"{speed:.2f}x"
                else:
                    percent = 0
                    eta_str = "--:--"
                    speed_str = "--"

                log_line = (
                    f"[{self._format_time(segment.start)} -> "
                    f"{self._format_time(segment.end)}] {segment.text.strip()}"
                )
                self.progress.emit(percent, eta_str, speed_str, log_line)

            if self._cancel:
                self.cancelled.emit()
                return

            txt_path, srt_path = self._save_outputs(segments)
            self.progress.emit(100, "00:00", "-", None)
            self.finished_ok.emit(txt_path, srt_path)

        except Exception as e:
            self.error.emit(str(e))

    # -- device selection --
    def _resolve_device(self):
        if self.device_choice == "cpu":
            return "cpu", "int8"
        if self.device_choice == "gpu":
            return "cuda", "float16"
        # auto
        try:
            import ctranslate2
            if ctranslate2.get_cuda_device_count() > 0:
                return "cuda", "float16"
        except Exception:
            pass
        return "cpu", "int8"

    # -- model download with real progress --
    def _download_model_with_progress(self, model_name, download_root):
        import fnmatch
        import requests
        from huggingface_hub import list_repo_files, hf_hub_url

        repo_id = MODEL_REPO_MAP.get(model_name)
        if not repo_id:
            raise ValueError(f"Unknown model: {model_name}")

        os.makedirs(download_root, exist_ok=True)

        all_files = list_repo_files(repo_id)
        files = [
            f for f in all_files
            if any(fnmatch.fnmatch(f, pat) for pat in MODEL_FILE_PATTERNS)
        ]
        if not files:
            raise RuntimeError("Empty file list from model repository")

        file_sizes = {}
        total_size = 0
        for filename in files:
            url = hf_hub_url(repo_id=repo_id, filename=filename)
            resp = requests.head(url, allow_redirects=True, timeout=15)
            size = int(resp.headers.get("Content-Length", 0))
            file_sizes[filename] = size
            total_size += size

        already_have = 0
        to_download = []
        for filename in files:
            dest_path = os.path.join(download_root, filename)
            expected = file_sizes.get(filename, 0)
            if (
                os.path.isfile(dest_path)
                and expected > 0
                and os.path.getsize(dest_path) == expected
            ):
                already_have += expected
            else:
                to_download.append(filename)

        if not to_download:
            self.log.emit(self._t("log_model_cached"))
            return True

        downloaded_total = already_have
        start_time = time.time()

        for filename in to_download:
            if self._cancel:
                raise DownloadCancelledError()

            url = hf_hub_url(repo_id=repo_id, filename=filename)
            dest_path = os.path.join(download_root, filename)
            os.makedirs(os.path.dirname(dest_path) or download_root, exist_ok=True)
            tmp_path = dest_path + ".part"

            with requests.get(url, stream=True, timeout=30) as r:
                r.raise_for_status()
                chunk_size = 256 * 1024
                with open(tmp_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=chunk_size):
                        if self._cancel:
                            raise DownloadCancelledError()
                        if not chunk:
                            continue
                        f.write(chunk)
                        downloaded_total += len(chunk)

                        elapsed = time.time() - start_time
                        speed_bps = (
                            (downloaded_total - already_have) / elapsed
                            if elapsed > 0 else 0
                        )
                        if total_size > 0:
                            percent = min(100, int(downloaded_total / total_size * 100))
                            remaining = max(0, total_size - downloaded_total)
                            eta_sec = remaining / speed_bps if speed_bps > 0 else 0
                            eta_str = self._format_time(eta_sec)
                        else:
                            percent = 0
                            eta_str = "--:--"

                        self.download_progress.emit(
                            percent,
                            self._format_size(downloaded_total),
                            self._format_size(total_size),
                            self._format_speed(speed_bps),
                            eta_str,
                        )
            os.replace(tmp_path, dest_path)

        return True

    def _save_outputs(self, segments):
        base = os.path.splitext(os.path.basename(self.file_path))[0]
        txt_path = os.path.join(self.output_dir, base + ".txt")
        srt_path = os.path.join(self.output_dir, base + ".srt")

        with open(txt_path, "w", encoding="utf-8") as f:
            for seg in segments:
                f.write(seg.text.strip() + "\n")

        with open(srt_path, "w", encoding="utf-8") as f:
            for i, seg in enumerate(segments, start=1):
                f.write(f"{i}\n")
                f.write(
                    f"{self._format_srt_time(seg.start)} --> "
                    f"{self._format_srt_time(seg.end)}\n"
                )
                f.write(seg.text.strip() + "\n\n")

        return txt_path, srt_path

    @staticmethod
    def _format_time(seconds):
        seconds = int(seconds)
        h, rem = divmod(seconds, 3600)
        m, s = divmod(rem, 60)
        if h > 0:
            return f"{h:02d}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

    @staticmethod
    def _format_srt_time(seconds):
        millis = int(round((seconds - int(seconds)) * 1000))
        seconds = int(seconds)
        h, rem = divmod(seconds, 3600)
        m, s = divmod(rem, 60)
        return f"{h:02d}:{m:02d}:{s:02d},{millis:03d}"

    @staticmethod
    def _format_size(num_bytes):
        if num_bytes <= 0:
            return "0 MB"
        mb = num_bytes / (1024 * 1024)
        if mb >= 1024:
            return f"{mb / 1024:.2f} GB"
        return f"{mb:.1f} MB"

    @staticmethod
    def _format_speed(bytes_per_sec):
        if bytes_per_sec <= 0:
            return "-"
        mb = bytes_per_sec / (1024 * 1024)
        if mb >= 1:
            return f"{mb:.2f} MB/s"
        kb = bytes_per_sec / 1024
        return f"{kb:.0f} KB/s"

# --------------------------------------------------------------------------
# GUI
# --------------------------------------------------------------------------
class DropArea(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAcceptDrops(True)
        self.setMinimumHeight(90)
        self.setStyleSheet(
            """
            QLabel {
                border: 2px dashed #888;
                border-radius: 8px;
                padding: 18px;
                font-size: 14px;
                color: #555;
            }
            """
        )
        self.main_window = None

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        paths = [u.toLocalFile() for u in urls if u.toLocalFile()]
        if paths and self.main_window:
            self.main_window.add_files(paths)

    def mousePressEvent(self, event):
        if self.main_window:
            self.main_window.choose_files()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang = "en"

        self.worker = None
        self.queue = []  # list of dict: {"path": str, "status": str}
        self.current_index = -1
        self._cancelled_queue = False
        self._paused = False
        self.sleep_blocker = SleepBlocker()

        self.output_dir = get_desktop_dir()

        self.resize(760, 740)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # top bar: UI language + GitHub link
        top_bar = QHBoxLayout()
        self.ui_lang_label = QLabel()
        top_bar.addWidget(self.ui_lang_label)
        self.ui_lang_combo = QComboBox()
        self.ui_lang_combo.addItem("English", "en")
        self.ui_lang_combo.addItem("Polski", "pl")
        self.ui_lang_combo.currentIndexChanged.connect(self.on_ui_language_changed)
        top_bar.addWidget(self.ui_lang_combo)
        top_bar.addStretch()
        self.github_label = QLabel()
        self.github_label.setTextFormat(Qt.TextFormat.RichText)
        self.github_label.setOpenExternalLinks(True)
        top_bar.addWidget(self.github_label)
        layout.addLayout(top_bar)

        self.drop_area = DropArea()
        self.drop_area.main_window = self
        layout.addWidget(self.drop_area)

        queue_btn_layout = QHBoxLayout()
        self.add_button = QPushButton()
        self.add_button.clicked.connect(self.choose_files)
        queue_btn_layout.addWidget(self.add_button)

        self.remove_button = QPushButton()
        self.remove_button.clicked.connect(self.remove_selected)
        queue_btn_layout.addWidget(self.remove_button)

        self.clear_button = QPushButton()
        self.clear_button.clicked.connect(self.clear_queue)
        queue_btn_layout.addWidget(self.clear_button)
        layout.addLayout(queue_btn_layout)

        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(
            QListWidget.SelectionMode.ExtendedSelection
        )
        layout.addWidget(self.list_widget)

        model_layout = QHBoxLayout()
        self.model_label_widget = QLabel()
        model_layout.addWidget(self.model_label_widget)
        self.model_combo = QComboBox()
        self.model_combo.addItems(MODELS)
        self.model_combo.setCurrentText("base")
        model_layout.addWidget(self.model_combo)

        self.device_label_widget = QLabel()
        model_layout.addWidget(self.device_label_widget)
        self.device_combo = QComboBox()
        model_layout.addWidget(self.device_combo)
        model_layout.addStretch()
        layout.addLayout(model_layout)

        out_layout = QHBoxLayout()
        self.output_label = QLabel()
        out_layout.addWidget(self.output_label, stretch=1)
        self.output_button = QPushButton()
        self.output_button.clicked.connect(self.choose_output_dir)
        out_layout.addWidget(self.output_button)
        layout.addLayout(out_layout)

        button_layout = QHBoxLayout()
        self.start_button = QPushButton()
        self.start_button.clicked.connect(self.start_transcription)
        self.start_button.setEnabled(False)
        button_layout.addWidget(self.start_button)

        self.pause_button = QPushButton()
        self.pause_button.clicked.connect(self.toggle_pause)
        self.pause_button.setEnabled(False)
        button_layout.addWidget(self.pause_button)

        self.cancel_button = QPushButton()
        self.cancel_button.clicked.connect(self.cancel_transcription)
        self.cancel_button.setEnabled(False)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)

        self.overall_label = QLabel("")
        layout.addWidget(self.overall_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)

        info_layout = QHBoxLayout()
        self.percent_label = QLabel()
        self.eta_label = QLabel()
        self.speed_label = QLabel()
        info_layout.addWidget(self.percent_label)
        info_layout.addStretch()
        info_layout.addWidget(self.eta_label)
        info_layout.addStretch()
        info_layout.addWidget(self.speed_label)
        layout.addLayout(info_layout)

        self.log_label = QLabel()
        layout.addWidget(self.log_label)
        self.log_edit = QTextEdit()
        self.log_edit.setReadOnly(True)
        layout.addWidget(self.log_edit, stretch=1)

        self.retranslate_ui()

    # -- i18n --
    def t(self, key, **kwargs):
        return tr(self.lang, key, **kwargs)

    def on_ui_language_changed(self):
        self.lang = self.ui_lang_combo.currentData()
        self.retranslate_ui()

    def retranslate_ui(self):
        self.setWindowTitle(self.t("window_title"))
        self.drop_area.setText(self.t("drop_area_text"))
        self.ui_lang_label.setText(self.t("ui_language_label"))
        self.github_label.setText(
            f'<a href="{GITHUB_URL}">{self.t("github_link")}</a>'
        )
        self.add_button.setText(self.t("add_files_btn"))
        self.remove_button.setText(self.t("remove_selected_btn"))
        self.clear_button.setText(self.t("clear_queue_btn"))
        self.model_label_widget.setText(self.t("model_label"))
        self.device_label_widget.setText(self.t("device_label"))

        current_device = self.device_combo.currentData() if self.device_combo.count() else "auto"
        self.device_combo.blockSignals(True)
        self.device_combo.clear()
        self.device_combo.addItem(self.t("device_auto"), "auto")
        self.device_combo.addItem(self.t("device_cpu"), "cpu")
        self.device_combo.addItem(self.t("device_gpu"), "gpu")
        idx = self.device_combo.findData(current_device)
        self.device_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.device_combo.blockSignals(False)

        self.output_label.setText(self.t("output_label", path=self.output_dir))
        self.output_button.setText(self.t("output_change_btn"))

        self.start_button.setText(self.t("start_btn"))
        self.pause_button.setText(
            self.t("resume_btn") if self._paused else self.t("pause_btn")
        )
        self.cancel_button.setText(self.t("cancel_btn"))

        self.percent_label.setText(self.t("percent_default"))
        self.eta_label.setText(self.t("eta_default"))
        self.speed_label.setText(self.t("speed_default"))

        self.log_label.setText(self.t("log_label"))

        self._refresh_list()

    # -- queue --
    def choose_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, self.t("open_files_dialog_title"), "", self.t("media_filter"),
        )
        if paths:
            self.add_files(paths)

    def add_files(self, paths):
        added = 0
        for p in paths:
            if p and os.path.isfile(p):
                self.queue.append({"path": p, "status": "pending"})
                added += 1
        if added:
            self._refresh_list()
            self.log_edit.append(self.t("msg_added_to_queue", count=added))
            self.start_button.setEnabled(True)

    def remove_selected(self):
        rows = sorted(
            {idx.row() for idx in self.list_widget.selectedIndexes()},
            reverse=True,
        )
        for row in rows:
            del self.queue[row]
        self._refresh_list()
        self.start_button.setEnabled(len(self.queue) > 0)

    def clear_queue(self):
        self.queue = []
        self._refresh_list()
        self.start_button.setEnabled(False)

    def _refresh_list(self):
        self.list_widget.clear()
        for item in self.queue:
            status_label = self.t(f"status_{item['status']}")
            self.list_widget.addItem(
                f"[{status_label}] {os.path.basename(item['path'])}"
            )

    # -- output dir --
    def choose_output_dir(self):
        path = QFileDialog.getExistingDirectory(
            self, self.t("output_dialog_title"), self.output_dir
        )
        if path:
            self.output_dir = path
            self.output_label.setText(self.t("output_label", path=self.output_dir))

    # -- start/cancel/pause + queue processing --
    def start_transcription(self):
        if not self.queue:
            return

        self.sleep_blocker.start()
        self._cancelled_queue = False
        self._paused = False
        self.current_index = -1
        self.set_controls_enabled(False)
        self._process_next()

    def _process_next(self):
        if self._cancelled_queue:
            self._queue_finished()
            return

        self.current_index += 1
        if self.current_index >= len(self.queue):
            self._queue_finished()
            return

        item = self.queue[self.current_index]
        item["status"] = "processing"
        self._refresh_list()
        self.overall_label.setText(
            self.t(
                "overall_file_progress",
                index=self.current_index + 1,
                total=len(self.queue),
                name=os.path.basename(item["path"]),
            )
        )
        self.progress_bar.setValue(0)
        self.percent_label.setText(self.t("percent_default"))
        self.eta_label.setText(self.t("eta_default"))
        self.speed_label.setText(self.t("speed_default"))

        model_name = self.model_combo.currentText()
        device_choice = self.device_combo.currentData()
        self.worker = TranscriptionWorker(
            item["path"], model_name, self.output_dir,
            device_choice=device_choice, lang=self.lang,
        )
        self.worker.progress.connect(self.on_progress)
        self.worker.download_progress.connect(self.on_download_progress)
        self.worker.finished_ok.connect(self.on_item_finished)
        self.worker.error.connect(self.on_item_error)
        self.worker.cancelled.connect(self.on_item_cancelled)
        self.worker.log.connect(self.log_edit.append)
        self.worker.start()

    def cancel_transcription(self):
        self._cancelled_queue = True
        if self.worker:
            self.worker.cancel()
            self.log_edit.append(self.t("msg_queue_cancelling"))
        self.cancel_button.setEnabled(False)
        self.pause_button.setEnabled(False)

    def toggle_pause(self):
        if not self.worker:
            return
        self._paused = not self._paused
        if self._paused:
            self.worker.pause()
        else:
            self.worker.resume()
        self.pause_button.setText(
            self.t("resume_btn") if self._paused else self.t("pause_btn")
        )

    def on_progress(self, percent, eta, speed, log_line):
        self.progress_bar.setValue(percent)
        self.percent_label.setText(f"{percent}%")
        self.eta_label.setText(f"ETA: {eta}")
        self.speed_label.setText(speed)
        if log_line:
            self.log_edit.append(log_line)

    def on_download_progress(self, percent, downloaded, total, speed, eta):
        self.progress_bar.setValue(percent)
        self.percent_label.setText(
            self.t("downloaded_of_total", downloaded=downloaded, total=total)
        )
        self.eta_label.setText(f"ETA: {eta}")
        self.speed_label.setText(speed)

    def on_item_finished(self, txt_path, srt_path):
        self.queue[self.current_index]["status"] = "done"
        self._refresh_list()
        self.log_edit.append(self.t("msg_saved", path=txt_path))
        self.log_edit.append(self.t("msg_saved", path=srt_path))
        self._process_next()

    def on_item_error(self, message):
        self.queue[self.current_index]["status"] = "error"
        self._refresh_list()
        path = self.queue[self.current_index]["path"]
        self.log_edit.append(
            self.t("msg_error_prefix", file=os.path.basename(path), error=message)
        )
        self._process_next()

    def on_item_cancelled(self):
        self.queue[self.current_index]["status"] = "cancelled"
        self._refresh_list()
        self._process_next()

    def _queue_finished(self):
        self.sleep_blocker.stop()
        self.set_controls_enabled(True)
        self._paused = False
        self.pause_button.setText(self.t("pause_btn"))

        if self._cancelled_queue:
            for i in range(max(self.current_index, 0), len(self.queue)):
                if self.queue[i]["status"] == "pending":
                    self.queue[i]["status"] = "cancelled"
            self._refresh_list()
            self.overall_label.setText(self.t("overall_cancelled"))
            self.log_edit.append(self.t("msg_queue_cancelled"))
        else:
            self.overall_label.setText(self.t("overall_all_done"))
            QMessageBox.information(
                self, self.t("dialog_done_title"), self.t("dialog_done_text")
            )

        self.worker = None
        self.current_index = -1

    def set_controls_enabled(self, enabled):
        self.add_button.setEnabled(enabled)
        self.remove_button.setEnabled(enabled)
        self.clear_button.setEnabled(enabled)
        self.model_combo.setEnabled(enabled)
        self.device_combo.setEnabled(enabled)
        self.output_button.setEnabled(enabled)
        self.start_button.setEnabled(enabled and len(self.queue) > 0)
        self.cancel_button.setEnabled(not enabled)
        self.pause_button.setEnabled(not enabled)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
