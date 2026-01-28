from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# What the User SENDS to us
class ExpenseCreate(BaseModel):
    title: str       # e.g., "Burger King"
    amount: float    # e.g., 1500.0
    category: str    # e.g., "Food", "Transport", "Bills"
    date: Optional[datetime] = None # Defaults to Now if empty

# What we SEND BACK (includes the ID)
class ExpenseResponse(ExpenseCreate):
    id: str
    user_email: str