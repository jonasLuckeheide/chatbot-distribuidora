"""
Webhook de WhatsApp — recibe mensajes de Meta y responde.
"""
from fastapi import APIRouter, Request, Query
from fastapi.responses import PlainTextResponse, Response

from app.services.whatsapp import whatsapp_client
from app.services.conversation import conversation_manager

router = APIRouter(prefix="/webhook", tags=["whatsapp-webhook"])


@router.get("")
async def verify_webhook(
    hub_mode: str = Query(default="", alias="hub.mode"),
    hub_challenge: str = Query(default="", alias="hub.challenge"),
    hub_verify_token: str = Query(default="", alias="hub.verify_token"),
):
    """
    Verificación del webhook (GET).
    Meta envía este request al configurar el webhook.
    """
    ...


@router.post("")
async def receive_message(request: Request):
    """
    Recibe mensajes entrantes (POST).
    Procesa cada mensaje y responde usando la máquina de conversación.
    """
    ...
