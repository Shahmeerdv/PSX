from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from datetime import datetime
from database import db  # <--- Import 'db' only, to be safe
from routes.auth_routes import get_current_user 

router = APIRouter()

# --- Define Collections Here ---
# This ensures it matches YOUR database exactly
expenses_collection = db["expenses"]
users_collection = db["users"]

# --- 1. DATA MODEL ---
class Expense(BaseModel):
    category: str
    amount: float
    date: str          
    description: str   

# --- 2. ADD EXPENSE ---
@router.post("/")
def add_expense(expense: Expense, current_user: str = Depends(get_current_user)):
    user = users_collection.find_one({"username": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    new_expense = {
        "user_id": str(user["_id"]),
        "category": expense.category,
        "amount": expense.amount,
        "date": expense.date,
        "description": expense.description,
        "created_at": datetime.utcnow()
    }
    
    result = expenses_collection.insert_one(new_expense)
    return {"message": "Expense added", "id": str(result.inserted_id)}

# --- 3. GET MY EXPENSES ---
@router.get("/")
def get_my_expenses(current_user: str = Depends(get_current_user)):
    user = users_collection.find_one({"username": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    cursor = expenses_collection.find({"user_id": str(user["_id"])})
    
    # We use 'user_expenses' variable name to avoid conflict with DB collection
    user_expenses = []
    for doc in cursor:
        user_expenses.append({
            "id": str(doc["_id"]),
            "category": doc["category"],
            "amount": doc["amount"],
            "date": doc["date"],
            "description": doc.get("description", "")
        })
    
    return user_expenses