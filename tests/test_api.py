"""Tests para la API Flask (endpoints de tickets)."""

import sys
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
_src = _root / "src"
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))

import pytest
from ticket_system.models import TicketStatus

# Importar app después de path para no depender del conftest
from api_server import app, store


@pytest.fixture
def client():
    """Cliente de prueba Flask. Usa el store global (mismo tickets.json en pruebas)."""
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_list_tickets_empty(client):
    """GET /api/tickets sin datos devuelve lista vacía (o la que haya en store)."""
    r = client.get("/api/tickets")
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, list)


def test_list_tickets_filter_invalid(client):
    """GET /api/tickets?status=INVALIDO devuelve 400."""
    r = client.get("/api/tickets?status=INVALIDO")
    assert r.status_code == 400
    assert "error" in r.get_json()


def test_create_ticket_success(client):
    """POST /api/tickets con datos válidos crea ticket y devuelve 201."""
    r = client.post(
        "/api/tickets",
        json={"title": "Test API", "requester": "test@test.com", "description": "Desc"},
    )
    assert r.status_code == 201
    data = r.get_json()
    assert data["title"] == "Test API"
    assert data["requester"] == "test@test.com"
    assert data["status"] == TicketStatus.OPEN.value
    assert "id" in data and "created_at" in data


def test_create_ticket_empty_title(client):
    """POST /api/tickets con título vacío devuelve 400."""
    r = client.post(
        "/api/tickets",
        json={"title": "   ", "requester": "u", "description": ""},
    )
    assert r.status_code == 400
    assert "error" in r.get_json()


def test_create_ticket_empty_requester(client):
    """POST /api/tickets sin requester válido devuelve 400."""
    r = client.post(
        "/api/tickets",
        json={"title": "T", "requester": "", "description": ""},
    )
    assert r.status_code == 400


def test_get_ticket_not_found(client):
    """GET /api/tickets/99999 devuelve 404."""
    r = client.get("/api/tickets/99999")
    assert r.status_code == 404
    assert "error" in r.get_json()


def test_patch_ticket_invalid_status(client):
    """PATCH con estado inválido devuelve 400."""
    # Crear un ticket primero
    cr = client.post("/api/tickets", json={"title": "P", "requester": "r", "description": ""})
    assert cr.status_code == 201
    tid = cr.get_json()["id"]
    r = client.patch(f"/api/tickets/{tid}", json={"status": "INVALID"})
    assert r.status_code == 400


def test_close_ticket(client):
    """POST /api/tickets/<id>/close actualiza estado a CLOSED."""
    cr = client.post("/api/tickets", json={"title": "Cerrar", "requester": "r", "description": ""})
    assert cr.status_code == 201
    tid = cr.get_json()["id"]
    r = client.post(f"/api/tickets/{tid}/close")
    assert r.status_code == 200
    assert r.get_json()["status"] == TicketStatus.CLOSED.value


def test_index_serves_html(client):
    """GET / devuelve HTML del frontend."""
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.content_type
    assert b"Sistema de Tickets" in r.data or b"tickets" in r.data.lower()
