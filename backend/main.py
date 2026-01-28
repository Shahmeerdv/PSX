from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import db  # <--- vital: triggers the DB connection
# 1. ADD ai_routes TO THE IMPORT 👇
from routes import auth_routes, stock_routes, expense_routes, ai_routes 

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Register Auth Routes
app.include_router(auth_routes.router, prefix="/api/auth", tags=["Authentication"])

# 2. Register Stock Routes
app.include_router(stock_routes.router, prefix="/api", tags=["Stocks"])

# 3. Register Expense Routes
app.include_router(expense_routes.router, prefix="/api/expenses", tags=["Expenses"])

# 4. Register AI Routes (NEW) 👇
app.include_router(ai_routes.router, prefix="/api/ai", tags=["AI"])

@app.get("/")
def home():
    return {"status": "Online", "mode": "Modular Backend"}
