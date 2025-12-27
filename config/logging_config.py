"""
Logging configuration for INFY-PROBE
Provides structured logging across the application
"""

import logging
import logging.config
import json
from pathlib import Path
from typing import Optional
from config.settings import settings


# Ensure logs directory exists
LOGS_DIR = Path(__file__).parent.parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)


LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S"
        },
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s() - %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S"
        },
        "json": {
            "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
            "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": settings.LOG_LEVEL,
            "formatter": "default",
            "stream": "ext://sys.stdout"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "DEBUG",
            "formatter": "detailed",
            "filename": str(LOGS_DIR / "infy_probe.log"),
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5
        },
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "ERROR",
            "formatter": "detailed",
            "filename": str(LOGS_DIR / "infy_probe_error.log"),
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5
        },
    },
    "loggers": {
        "": {  # root logger
            "level": settings.LOG_LEVEL,
            "handlers": ["console", "file", "error_file"]
        },
        "uvicorn.access": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False
        },
        "uvicorn.error": {
            "level": "INFO",
            "handlers": ["console", "error_file"],
            "propagate": False
        }
    }
}


def configure_logging() -> None:
    """Configure application logging"""
    logging.config.dictConfig(LOGGING_CONFIG)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)


class StructuredLogger:
    """Wrapper for structured logging with context"""
    
    def __init__(self, name: str):
        self.logger = get_logger(name)
        self._context = {}
    
    def set_context(self, **kwargs) -> None:
        """Set context for structured logging"""
        self._context.update(kwargs)
    
    def clear_context(self) -> None:
        """Clear logging context"""
        self._context.clear()
    
    def _format_message(self, msg: str) -> str:
        """Format message with context"""
        if self._context:
            context_str = json.dumps(self._context)
            return f"{msg} | context: {context_str}"
        return msg
    
    def debug(self, msg: str, **kwargs) -> None:
        self.set_context(**kwargs)
        self.logger.debug(self._format_message(msg))
    
    def info(self, msg: str, **kwargs) -> None:
        self.set_context(**kwargs)
        self.logger.info(self._format_message(msg))
    
    def warning(self, msg: str, **kwargs) -> None:
        self.set_context(**kwargs)
        self.logger.warning(self._format_message(msg))
    
    def error(self, msg: str, **kwargs) -> None:
        self.set_context(**kwargs)
        self.logger.error(self._format_message(msg))
    
    def critical(self, msg: str, **kwargs) -> None:
        self.set_context(**kwargs)
        self.logger.critical(self._format_message(msg))


# Configure logging on module import
configure_logging()
