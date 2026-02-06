import subprocess
import soundfile as sf
import sounddevice as sd
import numpy as np
import os
import time
import re
from tkinter import messagebox
from logger_config import get_logger


# ────────────────────────────────────────────────
# CẤU HÌNH
# ────────────────────────────────────────────────
PIPER_EXE = r"C:\Users\nam\anaconda3\Scripts\piper.exe"
MODEL_PATH = r"C:\Users\nam\Desktop\piper\models\en_US-joe-medium.onnx"
TEMP_WAV = r"C:\Users\nam\Desktop\piper\temp_output.wav"

logger = get_logger()


# ────────────────────────────────────────────────
# TIỆN ÍCH
# ────────────────────────────────────────────────
def split_sentences(text):
    """
    Tách câu để tạo pause tự nhiên
    """
    text = text.strip()
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s for s in sentences if s]


# ────────────────────────────────────────────────
# TTS + AUTO PAUSE
# ────────────────────────────────────────────────
def synthesize_with_pause(text, speed=1.0, progress_cb=None):
    logger.info(
        "Synthesize started | speed=%s | text_len=%d",
        speed, len(text)
    )

    sentences = split_sentences(text)
    final_audio = []
    sr = 22050

    if progress_cb:
        progress_cb(5)

    for i, sentence in enumerate(sentences):
        subprocess.run(
            [
                PIPER_EXE,
                "--model", MODEL_PATH,
                "--output-file", TEMP_WAV,
                "--length_scale", str(speed)
            ],
            input=sentence.strip() + "\n",
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=True
        )

        audio, sr = sf.read(TEMP_WAV, dtype="float32")
        if audio.ndim > 1:
            audio = np.mean(audio, axis=1)

        final_audio.append(audio)

        # Auto pause giống người thật
        pause = 0.35 if sentence.strip().endswith((".", "!", "?")) else 0.15
        final_audio.append(np.zeros(int(pause * sr)))

        if progress_cb:
            progress_cb(5 + int(70 * (i + 1) / len(sentences)))

    sf.write(TEMP_WAV, np.concatenate(final_audio), sr)

    if progress_cb:
        progress_cb(80)

    logger.info("Synthesize completed")
    return True



# ────────────────────────────────────────────────
# PHÁT ÂM THANH
# ────────────────────────────────────────────────
def play_audio():
    try:
        audio, sr = sf.read(TEMP_WAV, dtype="float32")
        if audio.ndim > 1:
            audio = np.mean(audio, axis=1)
        sd.play(audio, sr)
        sd.wait()
    except Exception as e:
        messagebox.showerror("Lỗi phát", str(e))


# ────────────────────────────────────────────────
# XUẤT MP3 SIÊU NHANH (FFMPEG)
# ────────────────────────────────────────────────
def save_to_mp3_ffmpeg(save_path):
    logger.info("MP3 export started | output=%s", save_path)
    start = time.time()

    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel", "error",
                "-i", TEMP_WAV,
                "-vn",
                "-ac", "1",
                "-ar", "44100",
                "-b:a", "160k",
                save_path
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE
        )

        logger.info(
            "MP3 export success | time=%.2fs",
            time.time() - start
        )
        return True

    except subprocess.CalledProcessError as e:
        logger.error("FFmpeg error: %s", e.stderr.decode())
        messagebox.showerror(
            "FFmpeg Error",
            "Không convert được MP3.\nKiểm tra FFmpeg PATH."
        )
        return False


# ────────────────────────────────────────────────
# CLEANUP
# ────────────────────────────────────────────────
def cleanup_temp():
    if os.path.exists(TEMP_WAV):
        try:
            os.remove(TEMP_WAV)
            logger.info("Temp WAV removed")
        except:
            pass
