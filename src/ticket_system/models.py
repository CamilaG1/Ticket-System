"""Modelos de dominio del sistema de tickets."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict


class TicketStatus(str, Enum):
    """Estados posibles de un ticket."""

    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


@dataclass
class Ticket:
    """Representa un ticket de soporte/incidencia."""

    id: int
    title: str
    description: str
    requester: str
    status: TicketStatus
    created_at: str
    updated_at: str

    def set_status(self, new_status: TicketStatus) -> None:
        """Actualiza el estado y la fecha de modificación."""
        self.status = new_status
        self.updated_at = utc_now_iso()

    def to_dict(self) -> Dict[str, Any]:
        """Serialización a diccionario para persistencia."""
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> Ticket:
        """Construye un Ticket desde un diccionario (ej. JSON). Lanza KeyError o ValueError si faltan campos o son inválidos."""
        required = ("id", "title", "description", "requester", "status", "created_at", "updated_at")
        for key in required:
            if key not in raw:
                raise KeyError(f"Falta el campo requerido: {key}")
        title = raw["title"]
        description = raw["description"]
        requester = raw["requester"]
        if title is None or requester is None:
            raise ValueError("title y requester no pueden ser null")
        return cls(
            id=int(raw["id"]),
            title=str(title).strip() or "",
            description=str(description) if description is not None else "",
            requester=str(requester).strip(),
            status=TicketStatus(raw["status"]),
            created_at=str(raw["created_at"]),
            updated_at=str(raw["updated_at"]),
        )


def utc_now_iso() -> str:
    """Marca temporal UTC en formato ISO (segundos)."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
