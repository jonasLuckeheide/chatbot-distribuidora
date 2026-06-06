# Agent Instructions — WhatsApp Chatbot Distribuidora

## Project
Chatbot de WhatsApp para facilitar pedidos de una distribuidora de productos de limpieza.
Permite a clientes armar pedidos via WhatsApp y al vendedor gestionarlos.

**Modelo híbrido:** Catálogo nativo de WhatsApp Business (navegación visual de productos)
+ Bot FastAPI (procesamiento de pedidos, precios por lista, cuenta corriente).

## Stack
- **Backend:** FastAPI (Python 3.11+), SQLAlchemy 2.0 async, Pydantic 2
- **Base de datos:** SQLite (desarrollo) → PostgreSQL (producción)
- **WhatsApp:** Meta Cloud API (Graph API) + Catálogo nativo WhatsApp Business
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
├── models/       ← SQLAlchemy ORM models (categoria, producto, lista_precio, etc.)
├── schemas/      ← Pydantic schemas
├── services/     ← Lógica de negocio
│   ├── whatsapp.py      ← Cliente HTTP para Meta Cloud API
│   ├── conversation.py  ← Máquina de estados de conversación
│   ├── parser.py        ← Parser de texto libre a productos
│   ├── catalog.py       ← CRUD de productos y categorías
│   ├── orders.py        ← Gestión de pedidos (crear, aprobar, cancelar)
│   └── finance.py       ← Cuenta corriente (pagos, deuda, límite)
└── main.py       ← FastAPI app entry point
```

## Architecture Decisions
- **Modelo híbrido:** El cliente navega productos con el catálogo nativo de WhatsApp (fotos, precios base). El bot solo procesa pedidos y aplica precios reales según lista.
- Mismo patrón de `core/` que kito-pos (config con pydantic-settings, DB async, JWT)
- SQLite para dev, PostgreSQL para prod (misma estrategia que kito-pos)
- La máquina de estados de conversación vive en `services/conversation.py`
- El cliente HTTP de WhatsApp en `services/whatsapp.py`
- El parser de texto en `services/parser.py` (interpreta mensajes tipo "3 Detergente, 2 Lavandina")
- Precios por lista: Base (+10%), Descuento, Inflado. Cada cliente pertenece a una lista.
- Autenticación del vendedor via JWT (mismo esquema que kito-pos)
- Flujo de aprobación: cliente confirma → Joni revisa → /aprobar → se envía al cargador

## Almacenamiento de sesiones de conversación
- Desarrollo: `dict` en memoria dentro de ConversationManager.
- Producción: Migrar a Redis para soportar múltiples instancias.

## Skills Disponibles
fastapi-python, fastapi-templates, postgresql-table-design, jwt-security,
multi-stage-dockerfile, docker-compose-orchestration, improve-codebase-architecture,
systematic-debugging
