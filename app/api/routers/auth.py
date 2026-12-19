from pydantic import BaseModel, ConfigDict, EmailStr, Field
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.models import User
from app.db.session import get_db
from app.security.auth import create_token, hash_password, verify_password
from app.security.auth import decode_token

router = APIRouter(prefix="/auth", tags=["auth"])
class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr; password: str = Field(min_length=12, max_length=128)


class RefreshRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    refresh_token: str = Field(min_length=20, max_length=4096)
@router.post("/register")
def register(body: Credentials, db: Session = Depends(get_db)):
    if db.query(User).filter_by(email=body.email).first(): raise HTTPException(409, "Email already registered")
    user = User(email=str(body.email), password_hash=hash_password(body.password)); db.add(user); db.commit(); db.refresh(user)
    return {"id": user.id, "email": user.email}
@router.post("/login")
def login(body: Credentials, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=str(body.email)).first()
    if not user or user.failed_logins >= 5 or not verify_password(body.password, user.password_hash):
        if user: user.failed_logins += 1; db.commit()
        raise HTTPException(401, "Invalid credentials")
    user.failed_logins = 0; db.commit()
    return {"access_token": create_token(user.id, user.role), "refresh_token": create_token(user.id, user.role, True), "token_type": "bearer"}


@router.post("/refresh")
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    claims = decode_token(body.refresh_token)
    if claims.get("type") != "refresh":
        raise HTTPException(401, "Refresh token required")
    user = db.get(User, claims["sub"])
    if not user:
        raise HTTPException(401, "User unavailable")
    return {
        "access_token": create_token(user.id, user.role),
        "refresh_token": create_token(user.id, user.role, True),
        "token_type": "bearer",
    }
