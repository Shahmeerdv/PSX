from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from google.oauth2 import id_token
from google.auth.transport import requests

# --- CONFIGURATION (Move these to a .env file later for production) ---
SECRET_KEY = "your_super_secret_key_change_this_in_production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 Days

# Password Hashing Tool
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 1. Password Hashing Logic
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# 2. JWT Token Logic (Create the "Wristband")
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# 3. Google Verification Logic
def verify_google_token(token: str):
    try:
        # This asks Google: "Is this user actually who they say they are?"
        # Replace 'YOUR_GOOGLE_CLIENT_ID' with the one you copied from Cloud Console
        # Or leave it None to skip audience check (okay for dev, bad for prod)
        id_info = id_token.verify_oauth2_token(token, requests.Request(), None) 
        
        return {
            "email": id_info.get("email"),
            "name": id_info.get("name"),
            "picture": id_info.get("picture"),
            "google_id": id_info.get("sub")
        }
    except ValueError as e:
        print(f"Token verification failed: {e}")
        return None