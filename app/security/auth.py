from datetime import datetime, timedelta, timezone
from argon2 import PasswordHasher
from jose import JWTError, jwt
from shared.config import get_settings
from shared.errors import SecurityError

hasher = PasswordHasher()
ALGORITHM = "HS256"

def hash_password(password: str) -> str: return hasher.hash(password)
def verify_password(password: str, hashed: str) -> bool:
    try: return hasher.verify(hashed, password)
    except Exception: return False
def create_token(user_id: str, role: str, refresh: bool = False) -> str:
    config = get_settings(); now = datetime.now(timezone.utc)
    expires = now + timedelta(days=config.refresh_token_days if refresh else 0, minutes=0 if refresh else config.access_token_minutes)
    return jwt.encode({"sub": user_id, "role": role, "type": "refresh" if refresh else "access", "iat": now, "exp": expires}, config.jwt_secret, algorithm=ALGORITHM)
def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, get_settings().jwt_secret, algorithms=[ALGORITHM])
    except JWTError as exc: raise SecurityError("Invalid or expired token") from exc
