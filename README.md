<<<<<<< HEAD
# Ticket-System
Ticket system in Python with CLI and web UI. Backend: Flask REST API. Frontend: vanilla JS. Storage: JSON file. Create, list, filter by status, update and close tickets.
=======
# Sistema de Tickets (Python)

Sistema de gestión de tickets por consola y por web: crear, listar, filtrar por estado, actualizar y cerrar. Los datos se guardan en un archivo JSON (ruta configurable).

## Estructura del proyecto

```
scriptPython/
├── main.py              # Punto de entrada (CLI)
├── api_server.py        # Servidor API + frontend web
├── requirements.txt
├── README.md
├── frontend/            # Interfaz web
│   ├── index.html
│   ├── style.css
│   └── app.js
├── src/
│   └── ticket_system/   # Paquete principal
│       ├── __init__.py
│       ├── config.py    # Configuración (env: STORAGE_PATH, FLASK_DEBUG, PORT)
│       ├── models.py    # Ticket, TicketStatus
│       ├── store.py     # TicketStore (memoria + JSON)
│       └── cli.py       # Menú interactivo
└── tests/
    ├── conftest.py      # Path y STORAGE_PATH temporal para tests
    ├── test_models.py
    ├── test_store.py
    └── test_api.py      # Tests de la API Flask
```

## Requisitos

- Python 3.10 o superior

## Instalación

```bash
cd scriptPython
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

## Uso

### Consola (CLI)

Desde la raíz del proyecto:

```bash
python main.py
```

### Web (API + frontend)

Para probar con interfaz en el navegador:

```bash
pip install -r requirements.txt
python api_server.py
```

Abre **http://127.0.0.1:5000** en el navegador. Podrás crear tickets, filtrar por estado y cambiar estado o cerrar desde la misma pantalla. Los datos se guardan en el mismo archivo que la CLI (por defecto `tickets.json` en la raíz).

#### Variables de entorno (opcionales)

| Variable      | Uso                                                                 |
|---------------|---------------------------------------------------------------------|
| `STORAGE_PATH`| Ruta del archivo JSON de tickets (por defecto: `./tickets.json`).  |
| `PORT`        | Puerto del servidor API (por defecto: 5000).                       |
| `FLASK_DEBUG` | `1` para activar modo debug; **no usar en producción**.            |

## Tests

Los tests usan un archivo temporal (no modifican `tickets.json`):

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Buenas prácticas aplicadas

- **Separación de responsabilidades**: modelos, almacenamiento, CLI y API en módulos distintos.
- **Tipado**: type hints en funciones y métodos (Python 3.10+).
- **Configuración**: `config.py` centraliza rutas y variables de entorno; debug desactivado por defecto.
- **API**: validación de JSON, códigos HTTP adecuados (400, 404, 503), manejo de errores de almacenamiento.
- **Modelos**: validación en `from_dict` (campos requeridos, sin `null` en título/requester).
- **Persistencia**: ruta configurable con `STORAGE_PATH`; mismo archivo para CLI y API.
- **Tests**: pruebas para modelos, store y API con `pytest`; fixtures con archivo temporal.
- **Logging**: en `store` para avisos de carga; en la API para errores de disco.
- **Fechas**: `datetime.now(timezone.utc)` (recomendado en Python 3.12+).
- **Serialización**: `to_dict` / `from_dict` en el modelo.
>>>>>>> 6779db3 (Initial commit)
