#!/usr/bin/env python3
"""Transkrypcja Whisper v0.2 - wersja jednoplikowa.

Nowosci w v0.2:
- kolejkowanie wielu plikow,
- blokada usypiania/hibernacji komputera na czas pracy,
- domyslny folder zapisu = Pulpit/Desktop.

Uruchamialne bezposrednio z ikony/menedzera plikow (jesli plik ma
ustawione prawo wykonywania) albo z terminala: python3 transkrypcja_whisper.py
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

MODELS = ["tiny", "base", "small", "medium", "large-v3"]


# --------------------------------------------------------------------------
# Pomocnicze: folder Pulpit/Desktop (cross-platform, z uwzglednieniem
# spolszczonych nazw folderow xdg-user-dirs, np. "Pulpit" zamiast "Desktop")
# --------------------------------------------------------------------------
def get_desktop_dir():
    home = os.path.expanduser("~")
    system = platform.system()

    if system == "Windows":
        base = os.environ.get("USERPROFILE", home)
        candidate = os.path.join(base, "Desktop")
        return candidate if os.path.isdir(candidate) else home

    # Linux / inne uniksy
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


# --------------------------------------------------------------------------
# Pomocnicze: blokada usypiania/hibernacji na czas transkrypcji
# --------------------------------------------------------------------------
class SleepBlocker:
    """Blokuje usypianie/hibernacje systemu na czas dzialania.
    Jesli mechanizm blokady jest niedostepny w systemie, dziala jako
    no-op (aplikacja i tak normalnie pracuje, po prostu bez gwarancji
    blokady usypiania).
    """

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

    # -- Windows --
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

    # -- Linux (systemd-inhibit) --
    def _start_linux(self):
        try:
            self._proc = subprocess.Popen(
                [
                    "systemd-inhibit",
                    "--what=idle:sleep:handle-lid-switch",
                    "--who=Transkrypcja Whisper",
                    "--why=Trwa transkrypcja pliku",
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


# --------------------------------------------------------------------------
# Worker
# --------------------------------------------------------------------------
class TranscriptionWorker(QThread):
    """Watek wykonujacy transkrypcje jednego pliku audio/wideo modelem Whisper."""

    progress = pyqtSignal(int, str, str, str)  # percent, eta, speed, log_line
    log = pyqtSignal(str)
    finished_ok = pyqtSignal(str, str)  # txt_path, srt_path
    error = pyqtSignal(str)
    cancelled = pyqtSignal()

    def __init__(self, file_path, model_name, output_dir,
                 device="cpu", compute_type="int8"):
        super().__init__()
        self.file_path = file_path
        self.model_name = model_name
        self.output_dir = output_dir
        self.device = device
        self.compute_type = compute_type
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            self.error.emit(
                "Brak biblioteki 'faster-whisper'. Zainstaluj: "
                "pip install faster-whisper"
            )
            return

        try:
            self.log.emit(f"Ladowanie modelu: {self.model_name}...")
            model = WhisperModel(
                self.model_name,
                device=self.device,
                compute_type=self.compute_type,
            )
            self.log.emit("Model zaladowany. Rozpoczynam transkrypcje...")

            segments_gen, info = model.transcribe(self.file_path, beam_size=5)
            total_duration = info.duration if info.duration else 0

            segments = []
            start_time = time.time()

            for segment in segments_gen:
                if self._cancel:
                    self.log.emit("Anulowano.")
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
            self.progress.emit(100, "00:00", "-", "Zakonczono.")
            self.finished_ok.emit(txt_path, srt_path)

        except Exception as e:
            self.error.emit(str(e))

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


# --------------------------------------------------------------------------
# GUI
# --------------------------------------------------------------------------
class DropArea(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setText(
            "Przeciagnij i upusc pliki audio/wideo tutaj (mozna wiele naraz)\n"
            "lub kliknij, aby wybrac"
        )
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
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Wybierz pliki audio/wideo", "",
            "Media (*.mp3 *.wav *.m4a *.flac *.ogg *.mp4 *.mkv *.avi *.mov);;"
            "Wszystkie pliki (*)",
        )
        if paths and self.main_window:
            self.main_window.add_files(paths)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Transkrypcja Whisper v0.2")
        self.resize(720, 700)

        self.worker = None
        self.queue = []  # lista dict: {"path": str, "status": str}
        self.current_index = -1
        self._cancelled_queue = False
        self.sleep_blocker = SleepBlocker()

        self.output_dir = get_desktop_dir()

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.drop_area = DropArea()
        self.drop_area.main_window = self
        layout.addWidget(self.drop_area)

        queue_btn_layout = QHBoxLayout()
        self.add_button = QPushButton("Dodaj pliki...")
        self.add_button.clicked.connect(self.choose_files)
        queue_btn_layout.addWidget(self.add_button)

        self.remove_button = QPushButton("Usun zaznaczone")
        self.remove_button.clicked.connect(self.remove_selected)
        queue_btn_layout.addWidget(self.remove_button)

        self.clear_button = QPushButton("Wyczysc kolejke")
        self.clear_button.clicked.connect(self.clear_queue)
        queue_btn_layout.addWidget(self.clear_button)
        layout.addLayout(queue_btn_layout)

        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(
            QListWidget.SelectionMode.ExtendedSelection
        )
        layout.addWidget(self.list_widget)

        model_layout = QHBoxLayout()
        model_layout.addWidget(QLabel("Model:"))
        self.model_combo = QComboBox()
        self.model_combo.addItems(MODELS)
        self.model_combo.setCurrentText("base")
        model_layout.addWidget(self.model_combo)
        model_layout.addStretch()
        layout.addLayout(model_layout)

        out_layout = QHBoxLayout()
        self.output_label = QLabel(f"Folder wyjsciowy: {self.output_dir}")
        out_layout.addWidget(self.output_label, stretch=1)
        self.output_button = QPushButton("Zmien...")
        self.output_button.clicked.connect(self.choose_output_dir)
        out_layout.addWidget(self.output_button)
        layout.addLayout(out_layout)

        button_layout = QHBoxLayout()
        self.start_button = QPushButton("Start")
        self.start_button.clicked.connect(self.start_transcription)
        self.start_button.setEnabled(False)
        button_layout.addWidget(self.start_button)

        self.cancel_button = QPushButton("Anuluj")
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
        self.percent_label = QLabel("0%")
        self.eta_label = QLabel("ETA: --:--")
        self.speed_label = QLabel("Predkosc: --")
        info_layout.addWidget(self.percent_label)
        info_layout.addStretch()
        info_layout.addWidget(self.eta_label)
        info_layout.addStretch()
        info_layout.addWidget(self.speed_label)
        layout.addLayout(info_layout)

        layout.addWidget(QLabel("Log:"))
        self.log_edit = QTextEdit()
        self.log_edit.setReadOnly(True)
        layout.addWidget(self.log_edit, stretch=1)

    # -- kolejka --
    def choose_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Wybierz pliki audio/wideo", "",
            "Media (*.mp3 *.wav *.m4a *.flac *.ogg *.mp4 *.mkv *.avi *.mov);;"
            "Wszystkie pliki (*)",
        )
        if paths:
            self.add_files(paths)

    def add_files(self, paths):
        added = 0
        for p in paths:
            if p and os.path.isfile(p):
                self.queue.append({"path": p, "status": "Oczekuje"})
                added += 1
        if added:
            self._refresh_list()
            self.log_edit.append(f"Dodano do kolejki: {added} plik(ow).")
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
            self.list_widget.addItem(
                f"[{item['status']}] {os.path.basename(item['path'])}"
            )

    # -- folder wyjsciowy --
    def choose_output_dir(self):
        path = QFileDialog.getExistingDirectory(
            self, "Wybierz folder wyjsciowy", self.output_dir
        )
        if path:
            self.output_dir = path
            self.output_label.setText(f"Folder wyjsciowy: {self.output_dir}")

    # -- start/anuluj/przetwarzanie kolejki --
    def start_transcription(self):
        if not self.queue:
            return

        self.sleep_blocker.start()
        self._cancelled_queue = False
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
        item["status"] = "W trakcie"
        self._refresh_list()
        self.overall_label.setText(
            f"Plik {self.current_index + 1} z {len(self.queue)}: "
            f"{os.path.basename(item['path'])}"
        )
        self.progress_bar.setValue(0)
        self.percent_label.setText("0%")
        self.eta_label.setText("ETA: --:--")
        self.speed_label.setText("Predkosc: --")

        model_name = self.model_combo.currentText()
        self.worker = TranscriptionWorker(item["path"], model_name, self.output_dir)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished_ok.connect(self.on_item_finished)
        self.worker.error.connect(self.on_item_error)
        self.worker.cancelled.connect(self.on_item_cancelled)
        self.worker.log.connect(self.log_edit.append)
        self.worker.start()

    def cancel_transcription(self):
        self._cancelled_queue = True
        if self.worker:
            self.worker.cancel()
            self.log_edit.append("Anulowanie kolejki (dokonczy biezacy fragment)...")
        self.cancel_button.setEnabled(False)

    def on_progress(self, percent, eta, speed, log_line):
        self.progress_bar.setValue(percent)
        self.percent_label.setText(f"{percent}%")
        self.eta_label.setText(f"ETA: {eta}")
        self.speed_label.setText(f"Predkosc: {speed}")
        if log_line:
            self.log_edit.append(log_line)

    def on_item_finished(self, txt_path, srt_path):
        self.queue[self.current_index]["status"] = "Gotowe"
        self._refresh_list()
        self.log_edit.append(f"Zapisano: {txt_path}")
        self.log_edit.append(f"Zapisano: {srt_path}")
        self._process_next()

    def on_item_error(self, message):
        self.queue[self.current_index]["status"] = "Blad"
        self._refresh_list()
        path = self.queue[self.current_index]["path"]
        self.log_edit.append(f"BLAD ({os.path.basename(path)}): {message}")
        self._process_next()

    def on_item_cancelled(self):
        self.queue[self.current_index]["status"] = "Anulowano"
        self._refresh_list()
        self._process_next()

    def _queue_finished(self):
        self.sleep_blocker.stop()
        self.set_controls_enabled(True)

        if self._cancelled_queue:
            for i in range(max(self.current_index, 0), len(self.queue)):
                if self.queue[i]["status"] == "Oczekuje":
                    self.queue[i]["status"] = "Anulowano"
            self._refresh_list()
            self.overall_label.setText("Anulowano.")
            self.log_edit.append("Kolejka anulowana.")
        else:
            self.overall_label.setText("Zakonczono cala kolejke.")
            QMessageBox.information(
                self, "Gotowe", "Transkrypcja calej kolejki zakonczona."
            )

        self.worker = None
        self.current_index = -1

    def set_controls_enabled(self, enabled):
        self.add_button.setEnabled(enabled)
        self.remove_button.setEnabled(enabled)
        self.clear_button.setEnabled(enabled)
        self.model_combo.setEnabled(enabled)
        self.output_button.setEnabled(enabled)
        self.start_button.setEnabled(enabled and len(self.queue) > 0)
        self.cancel_button.setEnabled(not enabled)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
