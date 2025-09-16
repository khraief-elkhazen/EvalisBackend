from models import SessionLocal
from auth import decode_jwt
from fastapi import HTTPException

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(token: str) -> dict:   
    """Get the current user from the JWT token."""
    try:
        payload = decode_jwt(token)
        return {
            "username": payload["username"],
            "type": payload["type"]
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))