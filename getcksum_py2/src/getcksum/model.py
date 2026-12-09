from dataclasses import dataclass, field
import hashlib
from pathlib import Path
from typing import Callable, Optional


@dataclass
class ChecksumState:
    file_path: str = ""
    file_size_bytes: Optional[int] = None
    checksum_hex: str = ""
    md5_hex: str = ""
    progress: int = 0
    status_text: str = "Ready — select a .bin file or enter a path."
    is_running: bool = False
    dark_mode: bool = False
    error_message: str = ""
    metadata: dict[str, str] = field(default_factory=dict)


def format_byte_size(num_bytes: int) -> str:
    units = ("B", "KB", "MB", "GB", "TB")
    size = float(num_bytes)
    for unit in units:
        if size < 1024.0 or unit == units[-1]:
            return f"{int(size)} B" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{num_bytes} B"


class ByteChecksumModel:
    def __init__(self, chunk_size: int = 16384) -> None:
        self.chunk_size = chunk_size
        self.state = ChecksumState()

    def set_file_path(self, raw_path: str) -> None:
        cleaned = raw_path.strip()
        self.state.file_path = cleaned
        self.state.checksum_hex = ""
        self.state.md5_hex = ""
        self.state.error_message = ""
        self.state.progress = 0

        if not cleaned:
            self.state.file_size_bytes = None
            self.state.status_text = "Ready — select a .bin file or enter a path."
            return

        candidate = Path(cleaned)
        if candidate.is_file():
            self.state.file_size_bytes = candidate.stat().st_size
            self.state.status_text = f"Selected ({format_byte_size(self.state.file_size_bytes)})"
        else:
            self.state.file_size_bytes = None
            self.state.status_text = "Path does not point to an existing file."

    def validate_target(self) -> Path:
        if not self.state.file_path:
            raise ValueError("Please select or enter a file path first.")
        target = Path(self.state.file_path)
        if not target.is_file():
            raise FileNotFoundError(f"File not found: {target}")
        return target

    def compute_checksum(
        self,
        target: Path,
        on_progress: Optional[Callable[[int], None]] = None,
    ) -> tuple[str, str]:
        total_bytes = max(1, target.stat().st_size)
        processed_bytes = 0
        total_sum = 0
        last_pct = -1
        md5_hasher = hashlib.md5()
        with target.open("rb") as stream:
            while True:
                chunk = stream.read(self.chunk_size)
                if not chunk:
                    break

                total_sum += sum(chunk)
                md5_hasher.update(chunk)
                processed_bytes += len(chunk)

                if on_progress is not None:
                    pct = min(100, (processed_bytes * 100) // total_bytes)
                    if pct != last_pct:
                        on_progress(pct)
                        last_pct = pct

        if on_progress is not None and last_pct < 100:
            on_progress(100)
            
        checksum_hex = f"0X{total_sum & 0xFFFFFFFF:08X}"
        md5_hex = md5_hasher.hexdigest().upper()
        return checksum_hex, md5_hex