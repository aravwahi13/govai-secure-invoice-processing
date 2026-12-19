from fastapi import Depends, Header
from sqlalchemy.orm import Session
from app.db.models import User
from app.db.session import get_db
from app.security.auth import decode_token
from shared.errors import SecurityError

def current_user(authorization: str = Header(...), db: Session = Depends(get_db)) -> User:
    if not authorization.startswith("Bearer "): raise SecurityError("Bearer token required")
    claims = decode_token(authorization[7:])
    if claims.get("type") != "access": raise SecurityError("Access token required")
    user = db.get(User, claims["sub"])
    if not user: raise SecurityError("User unavailable")
    return user
def require_roles(*roles: str):
    def dependency(user: User = Depends(current_user)) -> User:
        if user.role not in roles: raise SecurityError("Insufficient role")
        return user
    return dependency
