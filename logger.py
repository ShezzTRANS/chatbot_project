"""
logger.py — Centralised logging for the chatbot API.
"""

import logging
import logging.handlers
import sys
from config import config


def setup_logger(name: str = "chatbot") -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(getattr(logging, config.LOG_LEVEL.upper(), logging.INFO))

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console.setFormatter(fmt)
    logger.addHandler(console)

    if config.is_production:
        file_handler = logging.handlers.RotatingFileHandler(
            filename="chatbot.log",
            maxBytes=5 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8",
        )
        file_handler.setFormatter(fmt)
        logger.addHandler(file_handler)

    return logger


log = setup_logger()
