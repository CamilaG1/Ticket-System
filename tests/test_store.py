"""Tests para TicketStore."""

import tempfile
from pathlib import Path

import pytest

from ticket_system.models import TicketStatus
from ticket_system.store import TicketStore


@pytest.fixture
def temp_storage() -> Path:
    """Archivo JSON temporal para no tocar datos reales."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        path = Path(f.name)
    yield path
    path.unlink(missing_ok=True)


def test_create_and_get_ticket(temp_storage: Path) -> None:
    store = TicketStore(storage_path=temp_storage)
    t = store.create_ticket("Título", "Descripción", "requester@test.com")
    assert t.id == 1
    assert t.title == "Título"
    assert t.status == TicketStatus.OPEN

    got = store.get_ticket(1)
    assert got.id == t.id and got.title == t.title


def test_get_ticket_raises_if_not_found(temp_storage: Path) -> None:
    store = TicketStore(storage_path=temp_storage)
    with pytest.raises(KeyError, match="No existe un ticket con id=99"):
        store.get_ticket(99)


def test_list_tickets_empty(temp_storage: Path) -> None:
    store = TicketStore(storage_path=temp_storage)
    assert store.list_tickets() == []


def test_list_tickets_filter_by_status(temp_storage: Path) -> None:
    store = TicketStore(storage_path=temp_storage)
    store.create_ticket("A", "d", "r")
    store.create_ticket("B", "d", "r")
    store.update_status(2, TicketStatus.CLOSED)
    open_list = store.list_tickets(TicketStatus.OPEN)
    closed_list = store.list_tickets(TicketStatus.CLOSED)
    assert len(open_list) == 1 and open_list[0].id == 1
    assert len(closed_list) == 1 and closed_list[0].id == 2


def test_create_ticket_rejects_empty_title(temp_storage: Path) -> None:
    store = TicketStore(storage_path=temp_storage)
    with pytest.raises(ValueError, match="título"):
        store.create_ticket("  ", "desc", "req")


def test_create_ticket_rejects_empty_requester(temp_storage: Path) -> None:
    store = TicketStore(storage_path=temp_storage)
    with pytest.raises(ValueError, match="requester"):
        store.create_ticket("Title", "desc", "  ")


def test_persistence(temp_storage: Path) -> None:
    store1 = TicketStore(storage_path=temp_storage)
    store1.create_ticket("Persistido", "Desc", "user")
    store2 = TicketStore(storage_path=temp_storage)
    tickets = store2.list_tickets()
    assert len(tickets) == 1 and tickets[0].title == "Persistido"
