"""
Servidor API y frontend para el Sistema de Tickets.

Variables de entorno (opcionales):
  STORAGE_PATH  Ruta del archivo JSON de tickets.
  FLASK_DEBUG   1 para activar modo debug (no usar en producción).
  PORT          Puerto del servidor (por defecto 5000).

Ejecutar: python api_server.py
O con Flask: python -m flask --app api_server run
"""

import sys
from pathlib import Path

_root = Path(__file__).resolve().parent
_src = _root / "src"
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))

from flask import Flask, request, jsonify, send_from_directory
from ticket_system.config import get_flask_debug, get_flask_port, get_storage_path
from ticket_system.store import TicketStore
from ticket_system.models import TicketStatus

# Instancia única del store (misma persistencia que la CLI)
_storage_path = get_storage_path()
store = TicketStore(storage_path=_storage_path)

app = Flask(__name__, static_folder="frontend", static_url_path="")


@app.after_request
def _cors_headers(response):
    """Permite que el frontend en otro puerto o file:// pueda llamar a la API (desarrollo)."""
    if request.path.startswith("/api/"):
        origin = getattr(request, "origin", None) or "*"
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/api/tickets", methods=["OPTIONS"])
@app.route("/api/tickets/<path:sub>", methods=["OPTIONS"])
def _options_tickets(sub=None):
    """Responde preflight CORS para el navegador."""
    return "", 204


def _get_json() -> dict | None:
    """Obtiene el body JSON. Devuelve {} si no hay body; None si el JSON es inválido."""
    if request.is_json:
        data = request.get_json(silent=True)
        if data is None:
            return None  # JSON mal formado
    else:
        data = {}
    return data


@app.route("/")
def index() -> tuple:
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/tickets", methods=["GET"])
def list_tickets() -> tuple:
    status_param = request.args.get("status")
    if status_param:
        try:
            status = TicketStatus(status_param)
        except ValueError:
            return jsonify({"error": "Estado inválido"}), 400
    else:
        status = None
    try:
        tickets = store.list_tickets(status=status)
    except OSError as e:
        app.logger.warning("Error al listar tickets: %s", e)
        return jsonify({"error": "Error de almacenamiento"}), 503
    return jsonify([t.to_dict() for t in tickets])


@app.route("/api/tickets", methods=["POST"])
def create_ticket() -> tuple:
    data = _get_json()
    if data is None:
        return jsonify({"error": "Cuerpo JSON inválido"}), 400
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    requester = (data.get("requester") or "").strip()
    try:
        ticket = store.create_ticket(title=title, description=description, requester=requester)
        return jsonify(ticket.to_dict()), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except OSError as e:
        app.logger.warning("Error al guardar ticket: %s", e)
        return jsonify({"error": "Error de almacenamiento"}), 503


@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id: int) -> tuple:
    try:
        ticket = store.get_ticket(ticket_id)
        return jsonify(ticket.to_dict())
    except KeyError:
        return jsonify({"error": f"No existe ticket con id={ticket_id}"}), 404


@app.route("/api/tickets/<int:ticket_id>", methods=["PATCH"])
def update_ticket(ticket_id: int) -> tuple:
    data = _get_json()
    if data is None:
        return jsonify({"error": "Cuerpo JSON inválido"}), 400
    new_status = data.get("status")
    if not new_status:
        return jsonify({"error": "Falta 'status'"}), 400
    try:
        status = TicketStatus(new_status)
    except ValueError:
        return jsonify({"error": "Estado inválido"}), 400
    try:
        ticket = store.update_status(ticket_id, status)
        return jsonify(ticket.to_dict())
    except KeyError:
        return jsonify({"error": f"No existe ticket con id={ticket_id}"}), 404
    except OSError as e:
        app.logger.warning("Error al actualizar ticket: %s", e)
        return jsonify({"error": "Error de almacenamiento"}), 503


@app.route("/api/tickets/<int:ticket_id>/close", methods=["POST"])
def close_ticket(ticket_id: int) -> tuple:
    try:
        ticket = store.close_ticket(ticket_id)
        return jsonify(ticket.to_dict())
    except KeyError:
        return jsonify({"error": f"No existe ticket con id={ticket_id}"}), 404
    except OSError as e:
        app.logger.warning("Error al cerrar ticket: %s", e)
        return jsonify({"error": "Error de almacenamiento"}), 503


@app.errorhandler(500)
def _json_500(err):
    """Errores 500 en JSON para que el frontend pueda mostrar el mensaje."""
    app.logger.exception("Error 500: %s", err)
    return jsonify({"error": "Error interno del servidor"}), 500


if __name__ == "__main__":
    debug = get_flask_debug()
    port = get_flask_port()
    if debug:
        app.logger.warning("Modo debug activado. No usar en producción.")
    app.run(debug=debug, port=port, host="127.0.0.1")
