"""Configuración del proyecto (rutas y variables de entorno)."""

from __future__ import annotations

import os
from pathlib import Path

# Raíz del proyecto (donde están main.py y api_server.py)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_storage_path() -> Path:
    """Ruta del archivo JSON de tickets. Configurable con env STORAGE_PATH."""
    default = PROJECT_ROOT / "tickets.json"
    raw = os.environ.get("STORAGE_PATH", "")
    return Path(raw) if raw.strip() else default


def get_flask_debug() -> bool:
    """Debug de Flask. Activar solo en desarrollo (FLASK_DEBUG=1)."""
    return os.environ.get("FLASK_DEBUG", "").strip() in ("1", "true", "yes")


def get_flask_port() -> int:
    """Puerto del servidor API. Por defecto 5000."""
    raw = os.environ.get("PORT", os.environ.get("FLASK_RUN_PORT", "5000"))
    try:
        return int(raw)
    except ValueError:
        return 5000
