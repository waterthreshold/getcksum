from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable, Optional

from getcksum.model import ChecksumState


class ChecksumView:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("ChkSum")
        self.root.resizable(False, False)

        self._on_path_changed: Optional[Callable[[str], None]] = None
        self._on_browse_clicked: Optional[Callable[[], None]] = None
        self._on_calculate_clicked: Optional[Callable[[], None]] = None
        # self._on_copy_clicked: Optional[Callable[[], None]] = None
        self._on_theme_toggled: Optional[Callable[[bool], None]] = None
        
        self.path_var = tk.StringVar()
        self.checksum_var = tk.StringVar()
        self.md5_var = tk.StringVar()
        self._on_copy_checksum_clicked: Optional[Callable[[], None]] = None
        self._on_copy_md5_clicked: Optional[Callable[[], None]] = None
        self.status_var = tk.StringVar(value="Ready — select a .bin file or enter a path.")
        self.progress_var = tk.IntVar(value=0)
        
        self.dark_mode_var = tk.BooleanVar(value=False)

        self._apply_theme(dark=False)
        self._build_layout()
        self._bind_events()

    def _apply_theme(self, dark: bool) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")

        if dark:
            bg = "#1E2228"
            card_bg = "#272C34"
            fg = "#E2E6EC"
            muted = "#9AA4B2"
            border = "#3A414D"
            entry_bg = "#191D22"
            accent = "#6A99B8"
        else:
            bg = "#F4F6F9"
            card_bg = "#FFFFFF"
            fg = "#1F2937"
            muted = "#5A6577"
            border = "#CBD2DC"
            entry_bg = "#FFFFFF"
            accent = "#1E5AA8"

        self.root.configure(bg=bg)
        style.configure("App.TFrame", background=bg)
        style.configure("Card.TLabelframe", background=card_bg, bordercolor=border, borderwidth=1, relief="solid")
        style.configure("Card.TLabelframe.Label", background=card_bg, foreground=fg, font=("Segoe UI", 9, "bold"))
        style.configure("Card.TFrame", background=card_bg)
        style.configure("FieldLabel.TLabel", background=card_bg, foreground=fg, font=("Segoe UI", 9))
        style.configure("Status.TLabel", background=bg, foreground=muted, font=("Segoe UI", 8))
        style.configure("TCheckbutton", background=bg, foreground=fg, font=("Segoe UI", 8))
        style.configure("TButton", background=card_bg, foreground=fg, bordercolor=border, font=("Segoe UI", 9), padding=(10, 4))
        style.map("TButton", background=[("active", border)])
        style.configure("Accent.TButton", foreground=accent, font=("Segoe UI", 9, "bold"), padding=(14, 4))
        style.configure("TEntry", fieldbackground=entry_bg, foreground=fg, bordercolor=border)
        style.configure("Mono.TEntry", fieldbackground=entry_bg, foreground=fg, bordercolor=border, font=("Consolas", 10))
        style.configure("Horizontal.TProgressbar", troughcolor=card_bg, background=accent, bordercolor=border, thickness=14)

    def _build_layout(self) -> None:
        outer = ttk.Frame(self.root, style="App.TFrame", padding=14)
        outer.grid(row=0, column=0, sticky="nsew")

        file_card = ttk.Labelframe(outer, text="Target File", style="Card.TLabelframe", padding=12)
        file_card.grid(row=0, column=0, sticky="ew")

        ttk.Label(file_card, text="File path:", style="FieldLabel.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )
        self.path_entry = ttk.Entry(file_card, textvariable=self.path_var, width=44)
        self.path_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        self.browse_btn = ttk.Button(file_card, text="Browse...", command=self._handle_browse)
        self.browse_btn.grid(row=1, column=1, sticky="e")

        result_card = ttk.Labelframe(outer, text="Checksum (32-bit)", style="Card.TLabelframe", padding=12)
        result_card.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        
        ttk.Label(result_card, text="Byte Sum:", style="FieldLabel.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 6), pady=(0, 6)
        )
        
        self.checksum_entry = ttk.Entry(
            result_card, textvariable=self.checksum_var, style="Mono.TEntry", state="readonly", width=26
        )
        self.checksum_entry.grid(row=0, column=1, sticky="ew", padx=(0, 6))
        self.copy_checksum_btn = ttk.Button(
            result_card, text="Copy", command=self._handle_copy_checksum, state="disabled"
        )
        self.copy_checksum_btn.grid(row=0, column=2, padx=(0, 8), pady=(0, 6))
        self.calc_btn = ttk.Button(
            result_card, text="Calculate", style="Accent.TButton", command=self._handle_calculate
        )
        # self.copy_btn = ttk.Button(result_card, text="Copy", command=self._handle_copy_checksum, state="disabled")
        # self.copy_btn.grid(row=0, column=2, padx=(0, 8), pady=(0, 6))
        # self.calc_btn = ttk.Button(
            # result_card, text="Calculate", style="Accent.TButton", command=self._handle_calculate
        # )
        self.calc_btn.grid(row=0, column=3, rowspan=2, sticky="ns", pady=(0, 6))

        # Row 1: MD5 digest
        ttk.Label(result_card, text="MD5:", style="FieldLabel.TLabel").grid(
            row=1, column=0, sticky="w", padx=(0, 6)
        )
        self.md5_entry = ttk.Entry(
            result_card,
            textvariable=self.md5_var,
            style="Mono.TEntry",
            state="readonly",
            width=36,
        )
        self.md5_entry.grid(row=1, column=1, sticky="ew", padx=(0, 6))
        self.copy_md5_btn = ttk.Button(
            result_card, text="Copy", command=self._handle_copy_md5, state="disabled"
        )
        self.copy_md5_btn.grid(row=1, column=2, padx=(0, 8))
        # self.calc_btn.grid(row=0, column=2, sticky="e")

        progress_frame = ttk.Frame(outer, style="App.TFrame")
        progress_frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        progress_frame.columnconfigure(0, weight=1)

        self.progress_bar = ttk.Progressbar(
            progress_frame, orient="horizontal", mode="determinate", maximum=100,
            variable=self.progress_var, style="Horizontal.TProgressbar"
        )
        self.progress_bar.grid(row=0, column=0, sticky="ew")

        footer = ttk.Frame(progress_frame, style="App.TFrame")
        footer.grid(row=1, column=0, sticky="ew", pady=(6, 0))
        footer.columnconfigure(0, weight=1)

        self.status_label = ttk.Label(footer, textvariable=self.status_var, style="Status.TLabel")
        self.status_label.grid(row=0, column=0, sticky="w")

        self.theme_toggle = ttk.Checkbutton(
            footer, text="Dark mode", variable=self.dark_mode_var, command=self._handle_theme_toggle
        )
        self.theme_toggle.grid(row=0, column=1, sticky="e")

    def _bind_events(self) -> None:
        self.path_var.trace_add("write", lambda *_: self._handle_path_change())
        self.path_entry.bind("<Return>", lambda _e: self._handle_calculate())

    def bind_handlers(
        self,
        on_path_changed: Callable[[str], None],
        on_browse_clicked: Callable[[], None],
        on_calculate_clicked: Callable[[], None],
        on_copy_checksum_clicked: Callable[[], None],
        on_copy_md5_clicked: Callable[[], None],
        on_theme_toggled: Callable[[bool], None],
    ) -> None:
        self._on_path_changed = on_path_changed
        self._on_browse_clicked = on_browse_clicked
        self._on_calculate_clicked = on_calculate_clicked
        self._on_copy_checksum_clicked = on_copy_checksum_clicked
        self._on_copy_md5_clicked = on_copy_md5_clicked
        self._on_theme_toggled = on_theme_toggled

    def _handle_path_change(self) -> None:
        if self._on_path_changed:
            self._on_path_changed(self.path_var.get())

    def _handle_browse(self) -> None:
        if self._on_browse_clicked:
            self._on_browse_clicked()

    def _handle_calculate(self) -> None:
        if self._on_calculate_clicked:
            self._on_calculate_clicked()

    # def _handle_copy(self) -> None:
        # if self._on_copy_clicked:
            # self._on_copy_clicked()

    def _handle_theme_toggle(self) -> None:
        if self._on_theme_toggled:
            self._on_theme_toggled(bool(self.dark_mode_var.get()))
     
    def _handle_copy_checksum(self) -> None:
        if self._on_copy_checksum_clicked:
            self._on_copy_checksum_clicked()
   
    def _handle_copy_md5(self) -> None:
        if self._on_copy_md5_clicked:
            self._on_copy_md5_clicked()

    def prompt_file_path(self, current_path: str) -> Optional[str]:
        initial_dir = None
        if current_path:
            candidate = Path(current_path)
            if candidate.exists():
                initial_dir = str(candidate if candidate.is_dir() else candidate.parent)

        selected = filedialog.askopenfilename(
            parent=self.root,
            title="Select Binary File",
            initialdir=initial_dir,
            filetypes=[("Binary files (*.bin)", "*.bin"), ("All files (*.*)", "*.*")],
        )
        return selected if selected else None

    def copy_to_clipboard(self, text: str) -> None:
        if not text:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def show_warning(self, title: str, message: str) -> None:
        messagebox.showwarning(title, message, parent=self.root)

    def show_error(self, title: str, message: str) -> None:
        messagebox.showerror(title, message, parent=self.root)
        
    def render(self, state: ChecksumState) -> None:
        self._apply_theme(state.dark_mode)
        if self.dark_mode_var.get() != state.dark_mode:
            self.dark_mode_var.set(state.dark_mode)
        if self.path_var.get() != state.file_path:
            self.path_var.set(state.file_path)

        self.checksum_var.set(state.checksum_hex)
        self.md5_var.set(state.md5_hex)
        self.progress_var.set(state.progress)
        self.status_var.set(state.status_text)

        input_state = "disabled" if state.is_running else "normal"
        self.path_entry.configure(state=input_state)
        self.browse_btn.configure(state=input_state)
        self.calc_btn.configure(state=input_state)

        can_copy_sum = bool(state.checksum_hex) and not state.is_running
        can_copy_md5 = bool(state.md5_hex) and not state.is_running
        self.copy_checksum_btn.configure(state="normal" if can_copy_sum else "disabled")
        self.copy_md5_btn.configure(state="normal" if can_copy_md5 else "disabled")