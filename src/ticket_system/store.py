"""Almacenamiento de tickets en memoria con persistencia JSON."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

from ticket_system.models import Ticket, TicketStatus

logger = logging.getLogger(__name__)


class TicketStore:
    """
    Maneja tickets en memoria con persistencia a JSON.
    Ideal para demo o uso local: simple, claro y testeable.
    """

    def __init__(self, storage_path: str | Path = "tickets.json") -> None:
        self.storage = Path(storage_path)
        self._tickets: Dict[int, Ticket] = {}
        self._next_id: int = 1
        self.load()

    def load(self) -> None:
        """Carga tickets desde el archivo JSON si existe."""
        if not self.storage.exists():
            return

        try:
            data = json.loads(self.storage.read_text(encoding="utf-8"))
            items = data.get("tickets", [])
            self._next_id = int(data.get("next_id", 1))

            for raw in items:
                ticket = Ticket.from_dict(raw)
                self._tickets[ticket.id] = ticket

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            logger.warning("No se pudo cargar '%s': %s", self.storage, e)
            self._tickets = {}
            self._next_id = 1

    def save(self) -> None:
        """Persiste todos los tickets en JSON. Puede lanzar OSError (disco, permisos)."""
        payload = {
            "next_id": self._next_id,
            "tickets": [t.to_dict() for t in self._tickets.values()],
        }
        self.storage.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def create_ticket(
        self,
        title: str,
        description: str,
        requester: str,
    ) -> Ticket:
        """Crea un nuevo ticket en estado OPEN."""
        title = title.strip()
        requester = requester.strip()
        if not title:
            raise ValueError("El título no puede estar vacío.")
        if not requester:
            raise ValueError("El requester no puede estar vacío.")

        from ticket_system.models import utc_now_iso

        now = utc_now_iso()
        ticket = Ticket(
            id=self._next_id,
            title=title,
            description=description.strip(),
            requester=requester,
            status=TicketStatus.OPEN,
            created_at=now,
            updated_at=now,
        )
        self._tickets[ticket.id] = ticket
        self._next_id += 1
        self.save()
        return ticket

    def get_ticket(self, ticket_id: int) -> Ticket:
        """Obtiene un ticket por ID. Lanza KeyError si no existe."""
        if ticket_id not in self._tickets:
            raise KeyError(f"No existe un ticket con id={ticket_id}.")
        return self._tickets[ticket_id]

    def list_tickets(
        self,
        status: Optional[TicketStatus] = None,
    ) -> List[Ticket]:
        """Lista tickets, opcionalmente filtrados por estado (orden por ID)."""
        items = sorted(self._tickets.values(), key=lambda t: t.id)
        if status is None:
            return items
        return [t for t in items if t.status == status]

    def update_status(self, ticket_id: int, new_status: TicketStatus) -> Ticket:
        """Actualiza el estado de un ticket."""
        ticket = self.get_ticket(ticket_id)
        ticket.set_status(new_status)
        self.save()
        return ticket

    def close_ticket(self, ticket_id: int) -> Ticket:
        """Cierra un ticket (estado CLOSED)."""
        return self.update_status(ticket_id, TicketStatus.CLOSED)
