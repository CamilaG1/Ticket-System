"""Configuración de pytest: path, y STORAGE_PATH temporal para no tocar tickets.json real."""

import os
import sys
import tempfile
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
_src = _root / "src"
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))

# API y CLI usan get_storage_path(); en tests usamos un archivo temporal
_tmp_dir = tempfile.mkdtemp(prefix="ticket_system_test_")
os.environ["STORAGE_PATH"] = str(Path(_tmp_dir) / "tickets.json")
