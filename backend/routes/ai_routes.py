import httpx
from fastapi import APIRouter, HTTPException, Depends
from routes.auth_routes import get_current_user

router = APIRouter()

# 🔴 STEP 1: PASTE YOUR N8N URL HERE
N8N_NEWS_URL = "https://shamirr.app.n8n.cloud/webhook/get-news"

# --- FUNCTION 1: GET REAL-TIME NEWS ---
@router.get("/news/{symbol}")
async def get_stock_news(symbol: str, current_user: str = Depends(get_current_user)):
    print(f"Fetching news for: {symbol}") 
    
    try:
        async with httpx.AsyncClient() as client:
            # Calls n8n with ?symbol=OGDC
            response = await client.get(
                N8N_NEWS_URL,
                params={"symbol": symbol},
                timeout=15.0
            )
            
        if response.status_code != 200:
            print(f"n8n Error: {response.status_code}")
            return [] 
            
        # n8n returns a list of RSS items. We return them to frontend.
        return response.json()
        
    except Exception as e:
        print(f"Backend Error: {e}")
        return []