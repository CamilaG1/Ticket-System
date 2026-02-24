"""
Sistema de tickets: modelos, almacenamiento y CLI.
"""

from ticket_system.models import Ticket, TicketStatus
from ticket_system.store import TicketStore

__all__ = ["Ticket", "TicketStatus", "TicketStore"]
__version__ = "1.0.0"
