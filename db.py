import sqlite3
from typing import Optional

DATABASE = "chat.db" #nazwa bazy danych

def init_db(): #wlacza baze danych
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''') #tworzy tabele users z polami id, username ktory musi byc unique i password
    conn.commit() #zatwierdza zmiany
    conn.close() # zamyka pol. z baza danych

def add_user(username: str, hashed_password: str) -> bool: #dodawanie nowego uzytnika do bazy
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
        conn.commit()
        return True
    except sqlite3.IntegrityError: #daje false jezeli login sie powtarza
        return False
    finally:
        conn.close()

def get_user(username: str) -> Optional[dict]: #szukanie uzytknownika w bazie danych
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "username": row[1], "password": row[2]}
    return None
