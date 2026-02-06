import logging
from logging.handlers import RotatingFileHandler

LOG_FILE = "piper_app.log"

def get_logger():
    logger = logging.getLogger("PiperApp")

    if logger.handlers:
        return logger   # ⚠️ tránh add handler trùng

    logger.setLevel(logging.INFO)

    handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=2 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger
