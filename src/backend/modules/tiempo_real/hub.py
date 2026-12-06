"""Hub WebSocket en memoria para notificaciones en tiempo real (ADR-001)."""

import logging
from dataclasses import dataclass
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect

from backend.core.database import utc_now
from backend.core.enums import RolUsuario

logger = logging.getLogger(__name__)


@dataclass(eq=False)
class _ConexionCliente:
    websocket: WebSocket
    usuario_id: str
    rol: RolUsuario


class TiempoRealHub:
    """Gestiona conexiones WebSocket activas segmentadas por usuario y rol."""

    def __init__(self) -> None:
        self._conexiones: set[_ConexionCliente] = set()

    async def conectar(self, websocket: WebSocket, usuario_id: str, rol: RolUsuario) -> _ConexionCliente:
        await websocket.accept()
        conn = _ConexionCliente(websocket=websocket, usuario_id=usuario_id, rol=rol)
        self._conexiones.add(conn)
        return conn

    def desconectar(self, conn: _ConexionCliente) -> None:
        self._conexiones.discard(conn)

    async def emitir_evento_pedido(
        self,
        *,
        event: str,
        data: dict[str, Any],
        cliente_id: str | None = None,
    ) -> None:
        """Emite eventos de pedido a operadores/admin y al cliente propietario."""
        payload = {
            "event": event,
            "timestamp": utc_now().isoformat(),
            "data": data,
        }
        destinatarios = [
            c
            for c in list(self._conexiones)
            if c.rol in (RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN)
            or (cliente_id is not None and c.usuario_id == cliente_id)
        ]
        await self._enviar_lote(destinatarios, payload)

    async def emitir_alerta_stock_bajo(self, data: dict[str, Any]) -> None:
        """Notifica alerta de stock mínimo a administradores y operadores."""
        payload = {
            "event": "inventario.stock_bajo",
            "timestamp": utc_now().isoformat(),
            "data": data,
        }
        destinatarios = [
            c
            for c in list(self._conexiones)
            if c.rol in (RolUsuario.ADMIN, RolUsuario.CAJERO_MESERO)
        ]
        await self._enviar_lote(destinatarios, payload)

    async def _enviar_lote(
        self, destinatarios: list[_ConexionCliente], payload: dict[str, Any]
    ) -> None:
        for conn in destinatarios:
            try:
                await conn.websocket.send_json(payload)
            except (RuntimeError, WebSocketDisconnect) as exc:
                logger.warning("Desconectando WebSocket por error de envío: %s", exc)
                self.desconectar(conn)


hub_tiempo_real = TiempoRealHub()
