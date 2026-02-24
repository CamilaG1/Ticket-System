"""Tests para modelos (Ticket, TicketStatus)."""

import pytest

from ticket_system.models import Ticket, TicketStatus, utc_now_iso


def test_ticket_from_dict() -> None:
    raw = {
        "id": 1,
        "title": "Bug login",
        "description": "No puedo entrar",
        "requester": "user@test.com",
        "status": "OPEN",
        "created_at": "2025-01-01T12:00:00Z",
        "updated_at": "2025-01-01T12:00:00Z",
    }
    t = Ticket.from_dict(raw)
    assert t.id == 1
    assert t.title == "Bug login"
    assert t.status == TicketStatus.OPEN


def test_ticket_set_status_updates_updated_at() -> None:
    t = Ticket(
        id=1,
        title="T",
        description="D",
        requester="R",
        status=TicketStatus.OPEN,
        created_at="2025-01-01T12:00:00Z",
        updated_at="2025-01-01T12:00:00Z",
    )
    old_updated = t.updated_at
    t.set_status(TicketStatus.IN_PROGRESS)
    assert t.status == TicketStatus.IN_PROGRESS
    assert t.updated_at != old_updated


def test_ticket_to_dict_roundtrip() -> None:
    t = Ticket(
        id=2,
        title="Test",
        description="Desc",
        requester="req",
        status=TicketStatus.RESOLVED,
        created_at="2025-01-01T12:00:00Z",
        updated_at="2025-01-01T13:00:00Z",
    )
    d = t.to_dict()
    t2 = Ticket.from_dict(d)
    assert t2.id == t.id and t2.title == t.title and t2.status == t.status


def test_utc_now_iso_format() -> None:
    s = utc_now_iso()
    assert "Z" in s or "+" in s
    assert "T" in s


def test_from_dict_missing_key_raises() -> None:
    raw = {
        "id": 1,
        "title": "T",
        "description": "",
        "requester": "r",
        "status": "OPEN",
        "created_at": "2025-01-01T12:00:00Z",
    }
    with pytest.raises(KeyError, match="updated_at"):
        Ticket.from_dict(raw)
