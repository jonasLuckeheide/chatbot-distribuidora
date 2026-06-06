"""
Webhook de WhatsApp — recibe mensajes de Meta Cloud API y responde.
"""
from fastapi import APIRouter, Request, Query, Depends
from fastapi.responses import PlainTextResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.app_logging import get_logger
from app.services.whatsapp import whatsapp_client
from app.services.conversation import conversation_manager

router = APIRouter(prefix="/webhook", tags=["whatsapp-webhook"])
log = get_logger("webhook")


@router.get("/whatsapp")
async def verify_webhook(
    hub_mode: str = Query(default="", alias="hub.mode"),
    hub_challenge: str = Query(default="", alias="hub.challenge"),
    hub_verify_token: str = Query(default="", alias="hub.verify_token"),
):
    challenge = whatsapp_client.verify_webhook(
        hub_mode, hub_verify_token, hub_challenge
    )
    if challenge:
        return PlainTextResponse(content=challenge, status_code=200)
    return Response(status_code=403)


@router.post("/whatsapp")
async def receive_message(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    body = await request.json()
    log.info(f"Webhook recibido: {str(body)[:200]}")

    messages = whatsapp_client.parse_incoming_message(body)

    for msg in messages:
        from_number = msg["from"]
        text = msg.get("text")

        if not text:
            log.info(f"Mensaje sin texto de {from_number}")
            continue

        log.info(f"Mensaje de {from_number}: {text[:100]}")

        try:
            respuesta = await conversation_manager.handle_message(
                db, from_number, text
            )
            if respuesta:
                await whatsapp_client.send_text(from_number, respuesta)
        except Exception as e:
            log.error(f"Error procesando mensaje de {from_number}: {e}")
            await whatsapp_client.send_text(
                from_number,
                "Ups! Hubo un error. Intenta de nuevo en un momento o escribi 'menu'.",
            )

    return Response(status_code=200)
