from typing import Dict
from fastapi import WebSocket

active_connections: Dict[str, WebSocket] = {} #dict z wlaczonymi websocketami

async def connect_user(username: str, websocket: WebSocket):
    # jeśli user jest już online - rozłącz stare połączenie
    if username in active_connections:
        await active_connections[username].close()
    active_connections[username] = websocket #dodanie nowego uzytkownika LUB jego ponowne dodanie

async def disconnect_user(username: str): #disconnect
    if username in active_connections:
        del active_connections[username]

async def broadcast(message: str): #wysylka wiado do wszystkich uzytkownikow
    for connection in active_connections.values():
        await connection.send_text(message)
