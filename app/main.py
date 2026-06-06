"""
FastAPI application entry point.

Registra routers, middleware, y eventos startup/shutdown.
Sigue el mismo patrón que kito-pos (app/main.py).
"""
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Chatbot WhatsApp - Distribuidora Limpieza",
    version="0.1.0",
)


@app.get("/")
async def root():
    return {"status": "ok", "app": "whatsapp-chatbot"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
