"""
Cliente HTTP para WhatsApp Cloud API (Meta Graph API).

Envía y recibe mensajes a través de la API oficial de Meta.
Documentación: https://developers.facebook.com/docs/whatsapp/cloud-api
"""
import json
import httpx
from loguru import logger

from app.core.config import settings
from app.core.app_logging import get_logger

log = get_logger("whatsapp")


class WhatsAppClient:
    def __init__(self):
        self.base_url = (
            f"https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}"
            f"/{settings.WHATSAPP_PHONE_NUMBER_ID}"
        )
        self.token = settings.WHATSAPP_TOKEN

    @property
    def headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def send_text(self, to: str, text: str) -> dict:
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "text",
            "text": {"preview_url": False, "body": text[:4096]},
        }
        return await self._post(payload)

    async def send_interactive_list(
        self,
        to: str,
        header: str,
        body: str,
        button_text: str,
        sections: list[dict],
    ) -> dict:
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "interactive",
            "interactive": {
                "type": "list",
                "header": {"type": "text", "text": header[:60]},
                "body": {"text": body[:1024]},
                "action": {
                    "button": button_text[:20],
                    "sections": sections,
                },
            },
        }
        return await self._post(payload)

    async def send_interactive_buttons(
        self,
        to: str,
        body: str,
        buttons: list[dict],
    ) -> dict:
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "interactive",
            "interactive": {
                "type": "button",
                "body": {"text": body[:1024]},
                "action": {"buttons": buttons[:3]},
            },
        }
        return await self._post(payload)

    async def mark_as_read(self, message_id: str) -> dict:
        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id,
        }
        return await self._post(payload)

    def verify_webhook(
        self, mode: str, token: str, challenge: str
    ) -> str | None:
        if (
            mode == "subscribe"
            and token == settings.WHATSAPP_VERIFY_TOKEN
        ):
            return challenge
        return None

    def parse_incoming_message(self, body: dict) -> list[dict]:
        messages = []
        try:
            entries = body.get("entry", [])
            for entry in entries:
                changes = entry.get("changes", [])
                for change in changes:
                    value = change.get("value", {})
                    msg_objs = value.get("messages", [])
                    for msg in msg_objs:
                        from_number = msg.get("from", "")
                        msg_id = msg.get("id", "")
                        timestamp = msg.get("timestamp", "")

                        text = None
                        interactive = None

                        if msg.get("type") == "text":
                            text = msg["text"]["body"]
                        elif msg.get("type") == "interactive":
                            interactive = msg.get("interactive", {})

                        messages.append({
                            "from": from_number,
                            "id": msg_id,
                            "timestamp": timestamp,
                            "text": text,
                            "interactive": interactive,
                        })
        except Exception as e:
            log.error(f"Error parseando mensaje: {e}")

        return messages

    async def _post(self, payload: dict) -> dict:
        url = f"{self.base_url}/messages"
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    url, headers=self.headers, json=payload
                )
                if response.status_code not in (200, 201):
                    log.error(
                        f"WhatsApp API error {response.status_code}: {response.text}"
                    )
                return response.json()
        except Exception as e:
            log.error(f"Error enviando mensaje WhatsApp: {e}")
            return {"error": str(e)}


whatsapp_client = WhatsAppClient()
