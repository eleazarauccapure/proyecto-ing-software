"""Router WebSocket para suscripción en tiempo real a eventos de pedidos y alertas."""

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect, status

from backend.core.enums import RolUsuario
from backend.core.exceptions import UnauthorizedError
from backend.core.security import decode_access_token
from backend.modules.tiempo_real.hub import hub_tiempo_real

router = APIRouter(tags=["Tiempo Real"])


@router.websocket("/ws/eventos")
async def websocket_eventos(websocket: WebSocket, token: str = Query(...)) -> None:
    """Abre canal WebSocket autenticado vía JWT para recibir eventos operativos."""
    try:
        payload = decode_access_token(token)
        usuario_id = payload["sub"]
        rol = RolUsuario(payload["rol"])
    except (UnauthorizedError, ValueError):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    conn = await hub_tiempo_real.conectar(websocket, usuario_id=usuario_id, rol=rol)
    try:
        while True:
            # Mantiene viva la conexión; permite ping/keepalive del cliente.
            await websocket.receive_text()
    except WebSocketDisconnect:
        hub_tiempo_real.desconectar(conn)
