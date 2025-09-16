from dependencies import get_db,get_current_user
from models import User
from auth import create_jwt, verify_password, verify_otp
from schemas import LoginData
from fastapi import APIRouter, Depends, HTTPException
from logger_config import log_event

router = APIRouter()

@router.post("/login/admin")
def login_admin(data:LoginData,db=Depends(get_db)):
    user= db.query(User).filter(User.username==data.username).first()
    log_event(f"tentative de connection pour'{data.username}'", level="info")
    if not user:
        log_event(f"Utilisateur {data.username} inconnu", level="warning")
        raise HTTPException(401, "Utilisateur inconnu")
    if not verify_password(data.password,user.hashed_password):
        log_event(f"Mot de passe invalide pour {data.username}", level="warning")
        raise HTTPException(401, "Mot de passe invalide")
    if user.type.value != "admin":
        log_event(f"l'utilisateur'{data.username}' n'est pas un administrateur")
        raise HTTPException(401, "Non autorisé")

    if data.otp is None:
        log_event(f"Mot de passe correct pour {data.username}, attente OTP")
        return {"next": "otp"}
    if not verify_otp(user.secret_otp, data.otp):
        log_event(f"Échec OTP pour {data.username}", level="warning")
        raise HTTPException(401, "OTP invalide")
    token =create_jwt(data.username, "admin" )
    log_event(f"connexion reussite pour'{data.username}'",level="info")
    return {"token":token}
@router.post("/login/tutor")
def login_tutor(data:LoginData,db=Depends(get_db)):
    user= db.query(User).filter(User.username==data.username).first()
    log_event(f"tentative de connection pour'{data.username}'", level="info")
    if not user:
        log_event(f"Utilisateur {data.username} inconnu", level="warning")
        raise HTTPException(401, "Utilisateur inconnu")
    if not verify_password(data.password,user.hashed_password):
        log_event(f"Mot de passe invalide pour {data.username}", level="warning")
        raise HTTPException(401, "Mot de passe invalide")
    if user.type.value != "tuteur":
        log_event(f"l'utilisateur'{data.username}' n'est pas un tuteur")
        raise HTTPException(401, "Non autorisé")

    if data.otp is None:
        log_event(f"Mot de passe correct pour {data.username}, attente OTP")
        return {"next": "otp"}
    if not verify_otp(user.secret_otp, data.otp):
        log_event(f"Échec OTP pour {data.username}", level="warning")
        raise HTTPException(401, "OTP invalide")
    token =create_jwt(data.username, "tuteur" )
    log_event(f"connexion reussite pour'{data.username}'",level="info")
    return {"token":token}
@router.post("/token/refresh")
def refresh_token(current_user = Depends(get_current_user)):
    new_token = create_jwt(current_user["username"], current_user["type"])
    log_event(f"Token rafraîchi pour '{current_user["username"]}'", level="info")
    return {"token": new_token}