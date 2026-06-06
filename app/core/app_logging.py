"""
Logging con loguru.
Mismo patrón que kito-pos (core/app_logging.py).
"""
import sys

from loguru import logger
from app.core.config import settings

logger.remove()

logger.add(
    sys.stdout,
    format=(
        "<green>{time:HH:mm:ss}</green> | "
        "<level>{level:<7}</level> | "
        "<cyan>{extra[user]:<20}</cyan> | "
        "<level>{message}</level>"
    ),
    level=settings.LOG_LEVEL,
    colorize=True,
)


def get_logger(user: str = "system"):
    """Devuelve logger con contexto de usuario/sesión."""
    return logger.bind(user=user)
