from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, EmailStr, field_validator
from database import db
from auth import get_password_hash, verify_password, create_access_token, verify_google_token, SECRET_KEY, ALGORITHM
from jose import jwt, JWTError
from datetime import datetime
import re

router = APIRouter()
users_collection = db["users"]

# --- MODELS ---
class UserSignup(BaseModel):
    username: str
    email: EmailStr
    password: str

    @field_validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r"\d", v):
            raise ValueError('Password must contain at least one number')
        return v

class UserLogin(BaseModel):
    email: str
    password: str

class UserProfileUpdate(BaseModel):
    risk_tolerance: str
    monthly_budget: str

class GoogleLogin(BaseModel):
    token: str

# --- HELPER: Get Current User (The Gatekeeper) ---
# 
# This dependency intercepts requests to protected routes.
def get_current_user(request: Request):
    token = request.headers.get("Authorization")
    if not token:
        raise HTTPException(status_code=401, detail="Missing Token")
    try:
        token = token.split(" ")[1] # Remove "Bearer "
        
        # 
        # We decode the token to get the 'sub' (Subject), which we stored as the username.
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub") 
        
        if not username:
            raise HTTPException(status_code=401, detail="Invalid Token Payload")
        return username
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or Expired Token")

# --- ROUTES ---

@router.post("/register")
async def register(user: UserSignup):
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user.password)
    users_collection.insert_one({
        "username": user.username,
        "email": user.email,
        "password": hashed_password,
        "created_at": datetime.utcnow()
    })
    return {"message": "User created successfully"}

@router.post("/login")
async def login(user: UserLogin):
    db_user = users_collection.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    # IMPORTANT: We store 'username' in the token subject ('sub')
    # This ensures get_current_user returns the username later.
    access_token = create_access_token(data={"sub": db_user["username"]})
    return {"access_token": access_token, "token_type": "bearer", "username": db_user["username"]}

@router.post("/google-login")
async def google_login(login_data: GoogleLogin):
    try:
        google_info = verify_google_token(login_data.token)
        email = google_info["email"]
        name = google_info.get("name", "User")
        
        user = users_collection.find_one({"email": email})
        if not user:
            users_collection.insert_one({
                "username": name,
                "email": email,
                "password": "", 
                "created_at": datetime.utcnow(),
                "auth_provider": "google"
            })
            # If creating a new user, use their Google name as username
            username_to_store = name
        else:
            # If user exists, use their existing database username
            username_to_store = user["username"]
            
        access_token = create_access_token(data={"sub": username_to_store})
        return {"access_token": access_token, "token_type": "bearer", "username": username_to_store}
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid Google Token")

@router.get("/me")
def get_current_user_profile(username: str = Depends(get_current_user)):
    user = users_collection.find_one({"username": username})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "username": user["username"],
        "email": user["email"],
        "id": str(user["_id"]),
        "risk_tolerance": user.get("risk_tolerance", "Moderate"),
        "monthly_budget": user.get("monthly_budget", "0")
    }

@router.put("/me")
def update_user_profile(
    profile_data: UserProfileUpdate,
    username: str = Depends(get_current_user)
):
    result = users_collection.update_one(
        {"username": username},
        {"$set": {
            "risk_tolerance": profile_data.risk_tolerance,
            "monthly_budget": profile_data.monthly_budget
        }}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "Profile updated successfully"}