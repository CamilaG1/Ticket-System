"""
Punto de entrada del Sistema de Tickets (CLI).
Ejecutar desde la raíz del proyecto: python main.py
"""

import sys
from pathlib import Path

_root = Path(__file__).resolve().parent
_src = _root / "src"
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))

from ticket_system.cli import run
from ticket_system.config import get_storage_path


def main() -> None:
    run(store_path=get_storage_path())


if __name__ == "__main__":
    main()
