import logging
import os
from datetime import datetime

# Create logs directory if not exists
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Log file with timestamp
LOG_FILE = os.path.join(LOG_DIR, f"populate_{datetime.now().strftime('%Y-%m-%d')}.log")

# Configure root logger
logger = logging.getLogger("data_populator")
logger.setLevel(logging.DEBUG)

# File handler (detailed logs)
file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
file_handler.setLevel(logging.DEBUG)
file_formatter = logging.Formatter(
    "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
file_handler.setFormatter(file_formatter)

# Console handler (concise logs)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter("%(levelname)-8s | %(message)s")
console_handler.setFormatter(console_formatter)

# Attach both handlers
logger.addHandler(file_handler)
logger.addHandler(console_handler)

def get_logger(name: str = None) -> logging.Logger:
    """Return a named or child logger."""
    return logger if name is None else logger.getChild(name)
