# Agent Instructions — WhatsApp Chatbot Distribuidora

## Project
Chatbot de WhatsApp para facilitar pedidos de una distribuidora de productos de limpieza.
Permite a clientes armar pedidos via WhatsApp y al vendedor gestionarlos.

## Stack
- **Backend:** FastAPI (Python 3.11+), SQLAlchemy 2.0 async, Pydantic 2
- **Base de datos:** SQLite (desarrollo) → PostgreSQL (producción)
- **WhatsApp:** Meta Cloud API (Graph API)
- **Logging:** loguru
- **Testing:** pytest + pytest-asyncio

## Commands
```bash
# Activar venv (mismo que kito-pos)
& "D:\kito-pos-venv\Scripts\Activate.ps1"

# Instalar dependencias
pip install -r requirements.txt

# Correr servidor dev
uvicorn app.main:app --reload --port 8001

# Tests
pytest
```

## Project Structure
```
app/
├── api/          ← Endpoints HTTP (webhook de Meta, admin)
├── core/         ← Config, DB, seguridad, logging, seeder
├── models/       ← SQLAlchemy ORM models
├── schemas/      ← Pydantic schemas
├── services/     ← Lógica de negocio
└── main.py       ← FastAPI app entry point
```

## Architecture Decisions
- Mismo patrón de `core/` que kito-pos (config con pydantic-settings, DB async, JWT)
- SQLite para dev, PostgreSQL para prod (misma estrategia que kito-pos)
- La máquina de estados de conversación vive en `services/conversation.py`
- El cliente HTTP de WhatsApp en `services/whatsapp.py`
- Autenticación del vendedor via JWT (mismo esquema que kito-pos)

## Skills Disponibles
fastapi-python, fastapi-templates, postgresql-table-design, jwt-security,
multi-stage-dockerfile, docker-compose-orchestration, improve-codebase-architecture,
systematic-debugging
