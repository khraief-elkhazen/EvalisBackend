from config import JWT_SECRET, JWT_ALGORITHM, JWT_EXP_DELTA_SECONDS
import bcrypt
import pyotp
import jwt
from datetime import datetime, timedelta

# --- Password Functions ---
def hash_password(password: str) -> str:
    """Hash a plain password."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against a hashed version."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

# --- OTP Functions ---
def generate_otp_secret() -> str:
    """Generate a base32 secret for TOTP."""
    return pyotp.random_base32()

def verify_otp(secret: str, otp_code: str) -> bool:
    """Verify a TOTP code."""
    totp = pyotp.TOTP(secret)
    return totp.verify(otp_code)

# --- JWT Functions ---
def create_jwt(username: str, user_type: str) -> str:
    """Create a JWT token with username, type, and expiration."""
    expiration = datetime.utcnow() + timedelta(seconds=JWT_EXP_DELTA_SECONDS)
    payload = {
        "username": username,
        "type": user_type,
        "exp": expiration
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token

def decode_jwt(token: str) -> dict:
    """Decode a JWT, raise exception if expired or invalid."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise Exception("JWT has expired")
    except jwt.InvalidTokenError:
        raise Exception("Invalid JWT")

def refresh_jwt(token: str) -> str:
    """Refresh a JWT, keeping username and type, reset expiration."""
    payload = decode_jwt(token)  # will raise if invalid/expired
    return create_jwt(payload["username"], payload["type"])