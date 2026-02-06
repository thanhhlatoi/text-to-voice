"""
Giao diện GUI - Tkinter UI cho Piper TTS
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import os
from audio_logic import synthesize, play_audio, save_to_mp3, cleanup_temp
from logger_config import get_logger

logger = get_logger()
def on_click():
    logger.info("Play button clicked")
# ────────────────────────────────────────────────
# GIAO DIỆN
# ────────────────────────────────────────────────
class PiperGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Piper TTS - Tiếng Việt (Phát & Lưu MP3)")
        self.root.geometry("720x520")
        self.root.resizable(True, True)
        
        # Biến toàn cục cho tốc độ
        self.speed_var = tk.DoubleVar(value=1.0)
        
        self.setup_ui()
        
        
    def setup_ui(self):
        """Thiết lập giao diện"""
        font_text = ("Segoe UI", 11)
        
        # Nhãn hướng dẫn
        ttk.Label(self.root, text="Nhập văn bản cần đọc:", font=font_text).pack(
            pady=(15, 5), anchor="w", padx=15
        )
        
        # Text input
        self.text_input = scrolledtext.ScrolledText(
            self.root, wrap=tk.WORD, font=font_text,
            height=12, width=80, undo=True
        )
        self.text_input.pack(padx=15, pady=5, fill="both", expand=True)
        
        # Frame điều khiển tốc độ
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=10)
        
        ttk.Label(control_frame, text="Tốc độ nói:").pack(side="left", padx=5)
        speed_slider = ttk.Scale(
            control_frame, from_=0.5, to=2.0, orient="horizontal",
            variable=self.speed_var, length=180
        )
        speed_slider.pack(side="left", padx=5)
        ttk.Label(control_frame, textvariable=self.speed_var, width=5).pack(side="left")
        
        # Frame nút bấm
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="▶ Phát ngay", command=self.on_play_clicked).pack(
            side="left", padx=10
        )
        ttk.Button(btn_frame, text="💾 Lưu MP3", command=self.on_save_clicked).pack(
            side="left", padx=10
        )
        
        # Nhãn trạng thái
        self.status_label = ttk.Label(self.root, text="Sẵn sàng", font=("Segoe UI", 10))
        self.status_label.pack(pady=10)
        
        # Ghi chú ví dụ
        ttk.Label(self.root, 
                 text='Ví dụ: "Xin chào, đây là file MP3 được tạo từ Piper."',
                 foreground="gray", font=("Segoe UI", 9, "italic")).pack(pady=5)
        
        self.text_input.focus_set()
    
    def get_text(self):
        """Lấy văn bản từ input"""
        return self.text_input.get("1.0", tk.END).strip()
    
    def update_status(self, message, color="black"):
        """Cập nhật nhãn trạng thái"""
        self.status_label.config(text=message, foreground=color)
        self.root.update()
    
    def on_play_clicked(self):
        """Xử lý nút Phát"""
        text = self.get_text()
        if not text:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập văn bản!")
            return
        
        # Chạy trên thread riêng để không block UI
        threading.Thread(target=self._play_audio_thread, args=(text,), daemon=True).start()
    
    def _play_audio_thread(self, text):
        """Luồng phát âm thanh"""
        self.update_status("Đang tổng hợp...", "blue")
        
        if synthesize(text, self.speed_var.get()):
            self.update_status("Đang phát...", "green")
            play_audio()
            self.update_status("Sẵn sàng", "black")
        else:
            self.update_status("Lỗi tổng hợp", "red")
        
        cleanup_temp()
    
    def on_save_clicked(self):
        """Xử lý nút Lưu MP3"""
        text = self.get_text()
        if not text:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập văn bản!")
            return
        
        threading.Thread(target=self._save_mp3_thread, args=(text,), daemon=True).start()
    
    def _save_mp3_thread(self, text):
        """Luồng lưu MP3"""
        self.update_status("Đang tổng hợp và lưu MP3...", "blue")
        
        if synthesize(text, self.speed_var.get()):
            # Hỏi người dùng nơi lưu
            save_path = filedialog.asksaveasfilename(
                defaultextension=".mp3",
                filetypes=[("MP3 files", "*.mp3"), ("All files", "*.*")],
                title="Lưu file MP3"
            )
            
            if not save_path:
                self.update_status("Đã hủy lưu", "orange")
                cleanup_temp()
                return
            
            if save_to_mp3(save_path):
                self.update_status(f"Đã lưu: {os.path.basename(save_path)}", "green")
            else:
                self.update_status("Lỗi lưu MP3", "red")
        else:
            self.update_status("Lỗi tổng hợp", "red")
        
        cleanup_temp()

