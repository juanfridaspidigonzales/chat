import bcrypt
import jwt
from datetime import datetime, timedelta

SECRET_KEY = "meow" #klucz do podpisu tokenów jwt (cokolwiek to znaczy)
ALGORITHM = "HS256" #algorytm hashowania, w tym przypadku hmac 256 (cokolwiek to znaczy)

#hashuje hasło po czym zwraca string, musimy dekodować bo normalnie zwraca bajty
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

#sprawdza czy zwykle haslo zgadza sie z hashem
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())

#tworzy token jwt z polem sub (na nazwe uzytkownika) i exp czyli date wygasniecia, ustawione na 1h
def create_jwt(username: str) -> str:
    expiration = datetime.utcnow() + timedelta(hours=1)
    token = jwt.encode({"sub": username, "exp": expiration}, SECRET_KEY, algorithm=ALGORITHM) #kodowanie tokenu z pomoca klucza
    return token

def verify_jwt(token: str) -> str: #odszyfrowywanie i weryfikacja tokena
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload["sub"] #jezeli token wazny zwracamy sub (nazwa uzytkownika)
    except jwt.ExpiredSignatureError: #wygasł token
        return None
    except jwt.InvalidTokenError: #token niepoprawny
        return None
