import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import os
from audio_logic import (
    synthesize_with_pause,
    play_audio,
    save_to_mp3_ffmpeg,
    cleanup_temp
)
from logger_config import get_logger

logger = get_logger()


class PiperGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Piper TTS – YouTube Voice Tool")
        self.root.geometry("720x520")

        self.speed_var = tk.DoubleVar(value=1.0)
        self.setup_ui()

    def setup_ui(self):
        ttk.Label(self.root, text="Nhập văn bản:").pack(anchor="w", padx=15, pady=5)

        self.text_input = scrolledtext.ScrolledText(self.root, height=12)
        self.text_input.pack(fill="both", expand=True, padx=15)

        frame = ttk.Frame(self.root)
        frame.pack(pady=8)

        ttk.Label(frame, text="Tốc độ:").pack(side="left")
        ttk.Scale(frame, from_=0.5, to=2.0, variable=self.speed_var).pack(side="left", padx=5)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="▶ Play", command=self.play).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="💾 Save MP3", command=self.save).pack(side="left", padx=5)

        self.status = ttk.Label(self.root, text="Sẵn sàng")
        self.status.pack()

        self.progress = ttk.Progressbar(self.root, length=400)
        self.progress.pack(pady=5)

    def set_progress(self, v):
        self.progress["value"] = v
        self.root.update_idletasks()

    def get_text(self):
        return self.text_input.get("1.0", tk.END).strip()

    def play(self):
        threading.Thread(target=self._play_thread, daemon=True).start()

    def _play_thread(self):
        text = self.get_text()
        if not text:
            messagebox.showwarning("Thiếu text", "Nhập nội dung trước")
            return

        self.status.config(text="Đang tổng hợp...")
        synthesize_with_pause(text, self.speed_var.get(), self.set_progress)
        self.status.config(text="Đang phát...")
        play_audio()
        cleanup_temp()
        self.status.config(text="Xong")
        self.set_progress(0)

    def save(self):
        threading.Thread(target=self._save_thread, daemon=True).start()

    def _save_thread(self):
        text = self.get_text()
        if not text:
            return

        path = filedialog.asksaveasfilename(defaultextension=".mp3")
        if not path:
            return

        self.status.config(text="Đang xử lý...")
        synthesize_with_pause(text, self.speed_var.get(), self.set_progress)
        self.set_progress(85)
        save_to_mp3_ffmpeg(path)
        cleanup_temp()
        self.status.config(text=f"Đã lưu: {os.path.basename(path)}")
        self.set_progress(0)
