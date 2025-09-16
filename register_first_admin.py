from models import SessionLocal, User, init_db
from auth import hash_password, generate_otp_secret

def register_first_user(data):
    if(data["type"] != "admin"):
        raise ValueError("The first user must be an admin.")
    if data["username"] is None or data["password"] is None:
        raise ValueError("Username and password are required.")
    if len(data["password"]) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if len(data["username"]) < 3:
        raise ValueError("Username must be at least 3 characters long.")    
    init_db()
    db= SessionLocal()

    otp_secret = generate_otp_secret()
    hashed_password = hash_password(data["password"])
    new_user = User(username=data["username"], hashed_password=hashed_password, secret_otp=otp_secret, type=data["type"])
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    db.close()
    return otp_secret


if __name__ == "__main__":
    print(register_first_user({"username": "khrayef", "password": "12345678", "type": "admin"}))
