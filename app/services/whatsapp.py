"""
Cliente HTTP para WhatsApp Cloud API (Meta Graph API).

Envía/recibe mensajes usando la API oficial de Meta.
API docs: https://developers.facebook.com/docs/whatsapp/cloud-api
"""
import httpx
from loguru import logger

from app.core.config import settings


class WhatsAppClient:
    """
    Wrapper sobre la WhatsApp Cloud API.

    URL base: https://graph.facebook.com/{API_VERSION}/{PHONE_NUMBER_ID}
    """

    def __init__(self):
        self.base_url = (
            f"https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}"
            f"/{settings.WHATSAPP_PHONE_NUMBER_ID}"
        )
        self.token = settings.WHATSAPP_TOKEN
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def send_text(self, to: str, text: str) -> dict:
        """
        Envía un mensaje de texto simple.

        Args:
            to: Número de WhatsApp destino (ej: 54911XXXXXXXX)
            text: Texto del mensaje
        """
        ...

    async def send_interactive_list(
        self, to: str, header: str, body: str, sections: list[dict]
    ) -> dict:
        """
        Envía un mensaje interactivo con lista de opciones.

        Args:
            to: Número destino
            header: Título del mensaje
            body: Cuerpo del mensaje
            sections: Lista de secciones con opciones
        """
        ...

    async def send_catalog(self, to: str, products: list[dict]) -> dict:
        """
        Envía una vista de catálogo de productos.

        Args:
            to: Número destino
            products: Lista de productos a mostrar
        """
        ...

    def verify_webhook(self, mode: str, token: str, challenge: str) -> str | None:
        """
        Verifica el webhook de Meta en el handshake inicial.

        Args:
            mode: Modo de suscripción (debe ser 'subscribe')
            token: Token enviado por Meta para verificar
            challenge: Challenge string a devolver

        Returns:
            El challenge si la verificación es exitosa, None en caso contrario.
        """
        ...

    def parse_incoming_message(self, body: dict) -> list[dict]:
        """
        Parsea el payload entrante de la webhook y extrae los mensajes.

        Args:
            body: Payload JSON del webhook de Meta

        Returns:
            Lista de mensajes parseados con número, texto, timestamp.
        """
        ...


whatsapp_client = WhatsAppClient()
