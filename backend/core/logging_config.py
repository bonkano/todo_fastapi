import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from core.config import settings

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging() -> logging.Logger:
    """Configure la journalisation console et fichier rotatif pour l'API."""
    root_logger = logging.getLogger("todo_api")
    if root_logger.handlers:
        return root_logger

    level = getattr(logging, settings.LOG_LEVEL, logging.INFO)
    root_logger.setLevel(level)
    root_logger.propagate = False

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    if settings.LOG_FILE:
        log_path = Path(settings.LOG_FILE)
        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(
                log_path,
                maxBytes=5 * 1024 * 1024,
                backupCount=3,
                encoding="utf-8",
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
        except OSError as exc:
            root_logger.warning("Impossible d'ouvrir le fichier de log %s : %s", log_path, exc)

    if settings.IS_DEFAULT_SECRET:
        root_logger.warning(
            "SECRET_KEY par défaut utilisée. Définissez une clé secrète dans backend/.env avant le déploiement."
        )

    return root_logger


def get_logger(name: str) -> logging.Logger:
    """Retourne un logger rattaché à l'espace de noms todo_api."""
    return logging.getLogger(f"todo_api.{name}")
