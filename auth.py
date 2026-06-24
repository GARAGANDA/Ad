#Импорты
import jwt
from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from datetime import datetime, timedelta
import bcrypt

security = HTTPBearer()

class AuthHandler:
    
    secret = "96da794a3a96dd14f80886ba48a504b4c15b72a433f574b0cbd21b00a7b125d3"

    #хэширование пароля
    def get_password_hash(self, password: str) -> str:
        
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    #проверка пароля
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    #создание токена
    def encode_token(self, user_id: int, role: str) -> str:
        payload = {
            "exp": datetime.utcnow() + timedelta(minutes=30),
            "iat": datetime.utcnow(),
            "sub": str(user_id),   
            "rol": role,
        }
        return jwt.encode(payload, self.secret, algorithm="HS256")

    #проверка подписи и расшифровка токена
    def decode_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, self.secret, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Просрочено")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Плохой токен")
        
    #защита маршрутов
    def auth_wrapper(self, auth: HTTPAuthorizationCredentials = Security(security)):
        return self.decode_token(auth.credentials)