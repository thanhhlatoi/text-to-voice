"""
Entry point to run the Piper Tkinter GUI with logging and error handling.
"""
import os
import tkinter as tk
from tkinter import messagebox
from gui import PiperGUI
from logger_config import get_logger

import os
import time
import threading
import tkinter as tk
from tkinter import messagebox
from gui import PiperGUI
from logger_config import get_logger


logger = get_logger()

# Optional advanced resource reporting via psutil
try:
    import psutil
except Exception:
    psutil = None


def _start_resource_sampler(stop_event, interval=1.0):
    """Background thread sampling process RSS memory to determine peak usage."""
    if psutil is None:
        return None

    proc = psutil.Process(os.getpid())
    peak = 0

    def _run():
        nonlocal peak
        while not stop_event.is_set():
            try:
                rss = getattr(proc.memory_info(), 'rss', None)
                if rss is None:
                    # fallback: on some platforms memory_info() may be a tuple-like
                    rss = proc.memory_info().rss
                if rss and rss > peak:
                    peak = rss
            except Exception:
                pass
            stop_event.wait(interval)

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    return (t, lambda: peak)


def main():
    # Ensure working directory is the script directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    try:
        os.chdir(base_dir)
        logger.info(f"Set CWD to {base_dir}")
    except Exception:
        logger.exception("Failed to set working directory")

    stop_event = threading.Event()
    sampler = None
    proc = psutil.Process(os.getpid()) if psutil else None

    start_time = time.time()
    start_cpu = None
    if proc:
        try:
            start_cpu_times = proc.cpu_times()
            start_cpu = (getattr(start_cpu_times, 'user', 0.0) + getattr(start_cpu_times, 'system', 0.0))
            sampler = _start_resource_sampler(stop_event)
            if sampler:
                logger.info("Resource sampler started")
        except Exception:
            logger.exception("Failed to initialize resource monitoring")

    root = tk.Tk()
    try:
        logger.info("Starting Piper GUI")
        app = PiperGUI(root)
        root.mainloop()
    except Exception:
        logger.exception("Unhandled exception in GUI main loop")
        try:
            messagebox.showerror("Lỗi", "Đã xảy ra lỗi. Kiểm tra piper_app.log để biết chi tiết.")
        except Exception:
            pass
        raise
    finally:
        # Stop sampler and log summary metrics
        stop_event.set()
        end_time = time.time()
        elapsed = end_time - start_time

        if proc and start_cpu is not None:
            try:
                end_cpu_times = proc.cpu_times()
                end_cpu = (getattr(end_cpu_times, 'user', 0.0) + getattr(end_cpu_times, 'system', 0.0))
                cpu_seconds = max(0.0, end_cpu - start_cpu)
                cpu_percent_avg = (cpu_seconds / elapsed) * 100.0 if elapsed > 0 else 0.0

                final_rss = getattr(proc.memory_info(), 'rss', None)
                mem_percent = proc.memory_percent()
                peak_rss = None
                if sampler:
                    _, get_peak = sampler
                    try:
                        peak_rss = get_peak()
                    except Exception:
                        peak_rss = None

                def _mb(v):
                    return f"{(v or 0) / (1024*1024):.2f} MB"

                logger.info("--- Session resource summary ---")
                logger.info(f"Elapsed time: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
                logger.info(f"CPU time used: {cpu_seconds:.2f} seconds (avg {cpu_percent_avg:.2f}%)")
                logger.info(f"Final RSS: {_mb(final_rss)} | Memory%: {mem_percent:.2f}%")
                if peak_rss:
                    logger.info(f"Peak RSS (sampled): {_mb(peak_rss)}")
                logger.info("--- End summary ---")
            except Exception:
                logger.exception("Failed to collect final resource metrics")
        else:
            logger.info(f"Elapsed time: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")



if __name__ == "__main__":
    main()
