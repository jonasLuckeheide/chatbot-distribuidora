"""
Máquina de estados de la conversación.

Controla el flujo de diálogo entre el cliente y el bot:
- Estados: MENU, CATALOGO, CARRITO, CONFIRMAR_PEDIDO, etc.
- Transiciones entre estados según el mensaje del usuario.
"""
from enum import StrEnum
from dataclasses import dataclass, field


class ConversationState(StrEnum):
    """Estados posibles de la conversación."""
    INIT = "init"                    # Cliente nuevo, preguntar nombre
    MENU = "menu"                    # Menú principal
    CATEGORIA = "categoria"          # Viendo categorías
    PRODUCTO = "producto"            # Viendo productos de una categoría
    CARRITO = "carrito"              # Viendo carrito actual
    CONFIRMAR = "confirmar"          # Confirmando pedido
    ESPERANDO_CANTIDAD = "cantidad"  # Esperando cantidad de un producto


@dataclass
class ConversationSession:
    """Estado de la sesión de un cliente."""
    phone: str
    state: ConversationState = ConversationState.INIT
    cliente_id: int | None = None
    categoria_id: int | None = None
    cart: dict[int, int] = field(default_factory=dict)  # producto_id → cantidad


class ConversationManager:
    """
    Gestiona sesiones de conversación en memoria.

    Para producción se migrará a Redis o DB.
    """

    def __init__(self):
        self._sessions: dict[str, ConversationSession] = {}

    def get_session(self, phone: str) -> ConversationSession:
        """Obtiene o crea una sesión para un número de teléfono."""
        ...

    def handle_message(
        self, phone: str, message_text: str
    ) -> str:
        """
        Procesa un mensaje entrante y devuelve la respuesta del bot.

        Args:
            phone: Número de WhatsApp del cliente
            message_text: Texto del mensaje recibido

        Returns:
            Texto de respuesta del bot
        """
        ...

    def show_menu(self, session: ConversationSession) -> str:
        """Muestra el menú principal."""
        ...

    def show_categories(self, session: ConversationSession) -> str:
        """Muestra las categorías de productos."""
        ...

    def show_products(
        self, session: ConversationSession, categoria_nombre: str
    ) -> str:
        """Muestra los productos de una categoría."""
        ...

    def add_to_cart(
        self, session: ConversationSession, producto_nombre: str, cantidad: int
    ) -> str:
        """Agrega un producto al carrito."""
        ...

    def confirm_order(self, session: ConversationSession) -> str:
        """Confirma y crea el pedido."""
        ...


conversation_manager = ConversationManager()
