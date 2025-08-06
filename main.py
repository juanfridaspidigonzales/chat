from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException
from pydantic import BaseModel
import db, auth, ws_manager
from fastapi.staticfiles import StaticFiles
import uvicorn

app = FastAPI() #inicjalizacja fastapi

app.mount("/static", StaticFiles(directory="static", html=True), name="static") # statyczne pliki = front

class User(BaseModel): # model użytkownika
    username: str
    password: str

@app.on_event("startup") # wlaczenie bazy danych po starcie aplikacji
def startup():
    db.init_db()

@app.post("/register") # endpoint rejestracja
async def register(user: User):
    hashed = auth.hash_password(user.password) # hashowanie hasła
    success = db.add_user(user.username, hashed) #dodanie do bazy
    if not success:
        raise HTTPException(status_code=400, detail="User already exists") #w wypieprza info ze nick juz istnieje
    return {"msg": "User registered"} # zwraca info o powodzeniu

@app.post("/login") # endpoint logowania
async def login(user: User):
    db_user = db.get_user(user.username) # pobiera uzytkownika z bazy
    if not db_user or not auth.verify_password(user.password, db_user["password"]): #weryfikacja danych
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = auth.create_jwt(user.username) # tworzenie tokena jwt
    return {"access_token": token} #zwrocoenie tokena jwt

@app.websocket("/ws/chat") #websocket endpoint
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept() #akceptuje konekcje websocketa
    token = websocket.query_params.get("token")
    username = auth.verify_jwt(token)
    if not username:
        await websocket.close() #konczy polaczenie jezeli token jwt niewazny
        return
    await ws_manager.connect_user(username, websocket) #polacznie uzytnika
    try:
        while True:
            data = await websocket.receive_text() #odebranie wiadomosci od uzytnika
            await ws_manager.broadcast(f"{username}: {data}") #wyslanie jej do wszystkich uzytnikow
    except WebSocketDisconnect:
        await ws_manager.disconnect_user(username) #rozlaczanie uzytkownika

# endpoint tego czy to wgl dziala
@app.get("/")
async def root():
    return {"message": "Działa"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

#http://127.0.0.1:8000/static/index.html link do strony
