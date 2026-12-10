from dataclasses import dataclass
from pathlib import Path
import queue
import threading
from typing import Optional

from getcksum.model import ByteChecksumModel, format_byte_size
from getcksum.view import ChecksumView


@dataclass(frozen=True)
class _WorkerMessage:
    kind: str  # "progress" | "done" | "error"
    progress: int = 0
    checksum_hex: str = ""
    md5_hex: str = ""
    error: str = ""


class ChecksumController:
    def __init__(self, model: ByteChecksumModel, view: ChecksumView) -> None:
        self.model = model
        self.view = view
        self._queue: queue.Queue[_WorkerMessage] = queue.Queue()
        self._poll_after_id: Optional[str] = None

        self.view.bind_handlers(
            on_path_changed=self.handle_path_changed,
            on_browse_clicked=self.handle_browse,
            on_calculate_clicked=self.handle_calculate,
            on_copy_checksum_clicked=self.handle_copy_checksum,
            on_copy_md5_clicked=self.handle_copy_md5,
            on_theme_toggled=self.handle_theme_toggled,
        )
        self.view.render(self.model.state)

    def handle_path_changed(self, raw_path: str) -> None:
        if self.model.state.is_running:
            return
        self.model.set_file_path(raw_path)
        self.view.render(self.model.state)

    def handle_browse(self) -> None:
        if self.model.state.is_running:
            return
        selected = self.view.prompt_file_path(self.model.state.file_path)
        if selected:
            self.model.set_file_path(selected)
            self.view.render(self.model.state)

    def handle_calculate(self) -> None:
        if self.model.state.is_running:
            return

        try:
            target = self.model.validate_target()
        except ValueError as exc:
            self.view.show_warning("No File Selected", str(exc))
            return
        except FileNotFoundError as exc:
            self.view.show_error("Invalid File", str(exc))
            return

        self.model.state.is_running = True
        self.model.state.checksum_hex = ""
        self.model.state.md5_hex = ""
        self.model.state.error_message = ""
        self.model.state.progress = 0
        self.model.state.status_text = "Calculating checksum & MD5..."
        self.view.render(self.model.state)

        worker = threading.Thread(target=self._run_worker, args=(target,), daemon=True)
        worker.start()
        self._schedule_poll()
    def handle_copy_checksum(self) -> None:
        if not self.model.state.checksum_hex:
            return
        self.view.copy_to_clipboard(self.model.state.checksum_hex)
        self.model.state.status_text = f"Copied {self.model.state.checksum_hex} to clipboard."
        self.view.render(self.model.state)

    def handle_copy_md5(self) -> None:
        if not self.model.state.md5_hex:
            return
        self.view.copy_to_clipboard(self.model.state.md5_hex)
        self.model.state.status_text = f"Copied MD5 {self.model.state.md5_hex} to clipboard."
        self.view.render(self.model.state)
        
    def handle_copy(self) -> None:
        if not self.model.state.checksum_hex:
            return
        self.view.copy_to_clipboard(self.model.state.checksum_hex)
        self.model.state.status_text = f"Copied {self.model.state.checksum_hex} to clipboard."
        self.view.render(self.model.state)

    def _run_worker(self, target: Path) -> None:
        try:
            checksum_hex, md5_hex = self.model.compute_checksum(
                target,
                on_progress=lambda pct: self._queue.put(_WorkerMessage(kind="progress", progress=pct)),
            )
            self._queue.put(
                _WorkerMessage(kind="done", progress=100, checksum_hex=checksum_hex, md5_hex=md5_hex)
            )
        except Exception as exc:
            self._queue.put(_WorkerMessage(kind="error", error=str(exc)))

    def _schedule_poll(self) -> None:
        self._poll_after_id = self.view.root.after(30, self._poll_queue)

    def _poll_queue(self) -> None:
        finished = False
        try:
            while True:
                msg = self._queue.get_nowait()
                if msg.kind == "progress":
                    self.model.state.progress = msg.progress
                    self.model.state.status_text = f"Reading file... {msg.progress}%"
                elif msg.kind == "done":
                    self.model.state.progress = 100
                    self.model.state.checksum_hex = msg.checksum_hex
                    self.model.state.md5_hex = msg.md5_hex
                    self.model.state.is_running = False
                    size_str = (
                        f" ({format_byte_size(self.model.state.file_size_bytes)})"
                        if self.model.state.file_size_bytes is not None
                        else ""
                    )
                    self.model.state.status_text = f"Completed{size_str}."
                    finished = True
                elif msg.kind == "error":
                    self.model.state.progress = 0
                    self.model.state.is_running = False
                    self.model.state.error_message = msg.error
                    self.model.state.status_text = "Error during calculation."
                    self.view.render(self.model.state)
                    self.view.show_error("Checksum Error", msg.error)
                    finished = True
        except queue.Empty:
            pass

        self.view.render(self.model.state)
        if not finished:
            self._schedule_poll()
    def handle_theme_toggled(self, dark: bool) -> None:
        self.model.state.dark_mode = dark
        self.view.render(self.model.state)