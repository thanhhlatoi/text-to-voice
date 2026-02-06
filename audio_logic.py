import subprocess
import soundfile as sf
import sounddevice as sd
import numpy as np
import os
import time
from pydub import AudioSegment
from tkinter import messagebox
from logger_config import get_logger


# ────────────────────────────────────────────────
# CẤU HÌNH
# ────────────────────────────────────────────────
PIPER_EXE = r"C:\Users\nam\anaconda3\Scripts\piper.exe"
MODEL_PATH = r"C:\Users\nam\Desktop\piper\models\en_US-joe-medium.onnx"
TEMP_WAV = r"C:\Users\nam\Desktop\piper\temp_output.wav"
logger = get_logger()

def synthesize(text, speed):
    logger.info(
        "Synthesize started | speed=%s | text_len=%d",
        speed, len(text)
    )

# ────────────────────────────────────────────────
# HÀM XỬ LÝ ÂM THANH
# ────────────────────────────────────────────────
def synthesize(text, speed=1.0):
    """Tổng hợp giọng nói ra file WAV tạm"""
    try:
        subprocess.run(
            [
                PIPER_EXE,
                "--model", MODEL_PATH,
                "--output-file", TEMP_WAV,
                "--length_scale", str(speed),
            ],
            input=text.strip() + "\n",
            text=True,
            encoding='utf-8',
            errors='replace',
            capture_output=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        err = e.stderr or e.stdout or "Không rõ lỗi"
        messagebox.showerror("Lỗi Piper", f"Piper thất bại:\n{err}")
        return False


def play_audio():
    """Phát âm thanh từ file WAV tạm"""
    try:
        audio_data, sample_rate = sf.read(TEMP_WAV, dtype='float32')
        if len(audio_data.shape) > 1 and audio_data.shape[1] > 1:
            audio_data = np.mean(audio_data, axis=1)
        sd.play(audio_data, sample_rate)
        sd.wait()
    except Exception as e:
        messagebox.showerror("Lỗi phát", str(e))


def save_to_mp3(save_path):
    """Convert WAV tạm sang MP3 và lưu"""
    try:
        audio = AudioSegment.from_wav(TEMP_WAV)
        audio.export(save_path, format="mp3", bitrate="192k")
        return True
    except Exception as e:
        messagebox.showerror("Lỗi convert MP3", 
                           f"Không convert được:\n{str(e)}\n(Kiểm tra FFmpeg đã cài & thêm PATH chưa?)")
        return False


def cleanup_temp():
    """Xóa file WAV tạm"""
    if os.path.exists(TEMP_WAV):
        try:
            time.sleep(0.5)
            os.remove(TEMP_WAV)
        except:
            pass
