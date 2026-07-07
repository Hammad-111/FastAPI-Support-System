import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()

# ticket_id -> connected websockets
clients = {}


async def broadcast(ticket_id: int, event: str, data: dict):
    message = json.dumps({"event": event, "data": data})
    for ws in clients.get(ticket_id, []):
        await ws.send_text(message)


@router.websocket("/ws/tickets/{ticket_id}")
async def ticket_ws(ticket_id: int, websocket: WebSocket):
    await websocket.accept()
    clients.setdefault(ticket_id, []).append(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        if ticket_id in clients:
            clients[ticket_id] = [ws for ws in clients[ticket_id] if ws != websocket]
