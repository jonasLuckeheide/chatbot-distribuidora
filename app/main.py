"""
FastAPI application entry point.

Registra routers, middleware, y eventos startup/shutdown.
Sigue el mismo patrón que kito-pos (app/main.py).
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from dotenv import load_dotenv

from app.core.config import settings
from app.models import Base
from app.core.database import engine
from app.core.app_logging import logger
from app.api import webhook, admin

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Creando tablas en la base de datos...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Tablas creadas.")
    yield
    await engine.dispose()


app = FastAPI(
    title="Chatbot WhatsApp - Distribuidora Limpieza",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(webhook.router)
app.include_router(admin.router)


@app.get("/")
async def root():
    return {"status": "ok", "app": "whatsapp-chatbot"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
