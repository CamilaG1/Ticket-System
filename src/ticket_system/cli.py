"""Interfaz de línea de comandos del sistema de tickets."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from ticket_system.models import Ticket, TicketStatus
from ticket_system.store import TicketStore

MENU = """
=== Ticket System ===
1) Crear ticket
2) Listar tickets
3) Listar tickets por estado
4) Ver ticket por id
5) Cambiar estado
6) Cerrar ticket
0) Salir
"""


def print_ticket(ticket: Ticket) -> None:
    """Imprime un ticket formateado en consola."""
    print(
        f"#{ticket.id} [{ticket.status}] {ticket.title}\n"
        f"  requester: {ticket.requester}\n"
        f"  created:   {ticket.created_at}\n"
        f"  updated:   {ticket.updated_at}\n"
        f"  desc:      {ticket.description}\n"
    )


def prompt_int(msg: str) -> int:
    """Pide al usuario un entero; lanza ValueError si no es válido."""
    raw = input(msg).strip()
    if not raw.isdigit():
        raise ValueError("Se esperaba un número entero.")
    return int(raw)


def prompt_status() -> TicketStatus:
    """Pide al usuario elegir un estado válido."""
    print("Estados disponibles:")
    for s in TicketStatus:
        print(f" - {s.value}")
    raw = input("Nuevo estado: ").strip().upper()
    try:
        return TicketStatus(raw)
    except ValueError as exc:
        raise ValueError("Estado inválido.") from exc


def run(
    store_path: Optional[Path] = None,
) -> None:
    """Bucle principal del menú CLI."""
    path = store_path or Path("tickets.json")
    store = TicketStore(storage_path=path)

    while True:
        print(MENU)
        choice = input("Elegí una opción: ").strip()

        try:
            if choice == "1":
                title = input("Título: ")
                description = input("Descripción: ")
                requester = input("Requester: ")
                ticket = store.create_ticket(title, description, requester)
                print("\nTicket creado:")
                print_ticket(ticket)

            elif choice == "2":
                tickets = store.list_tickets()
                if not tickets:
                    print("No hay tickets.\n")
                else:
                    for t in tickets:
                        print_ticket(t)

            elif choice == "3":
                status = prompt_status()
                tickets = store.list_tickets(status)
                if not tickets:
                    print(f"No hay tickets con estado {status.value}.\n")
                else:
                    for t in tickets:
                        print_ticket(t)

            elif choice == "4":
                ticket_id = prompt_int("ID de ticket: ")
                ticket = store.get_ticket(ticket_id)
                print_ticket(ticket)

            elif choice == "5":
                ticket_id = prompt_int("ID de ticket: ")
                status = prompt_status()
                ticket = store.update_status(ticket_id, status)
                print("\nTicket actualizado:")
                print_ticket(ticket)

            elif choice == "6":
                ticket_id = prompt_int("ID de ticket: ")
                ticket = store.close_ticket(ticket_id)
                print("\nTicket cerrado:")
                print_ticket(ticket)

            elif choice == "0":
                print("Chau!")
                break

            else:
                print("Opción inválida.\n")

        except (ValueError, KeyError, OSError) as e:
            print(f"[ERROR] {e}\n")
