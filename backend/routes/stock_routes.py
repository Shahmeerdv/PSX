from fastapi import APIRouter, Query
import aiohttp
import asyncio

router = APIRouter()

# --- 1. NEW SECTOR DATA ---
# KSE-100 REPRESENTATIVE LIST (~95 Stocks)
WATCHLIST_DATA = {
    "Banks": ["MEBL", "MCB", "UBL", "HBL", "BAHL", "BAFL", "AKBL", "FABL", "BOP", "HMB", "SNBL", "JSBL"],
    "Tech": ["SYS", "TRG", "AVN", "NETSOL", "OCTOPUS", "AIRLINK", "PTC"],
    "Oil & Gas": ["OGDC", "PPL", "MARI", "POL", "PSO", "SHEL", "ATRL", "NRL", "HASCOL", "CNERGY", "PRL"],
    "Cement": ["LUCK", "DGKC", "MLCF", "CHCC", "PIOC", "FCCL", "KOHC", "BWCL", "FECTC", "GLCLA"],
    "Fertilizer": ["ENGRO", "EFERT", "FFC", "FFBL", "FATIMA", "AHCL"],
    "Power": ["HUBC", "KAPCO", "NCPL", "NPL", "LALPIR", "PKGP", "KEL", "SPWL"],
    "Chemicals": ["EPCL", "LOTCHEM", "COLG", "DOL", "AGP", "ICI"],
    "Food": ["UNITY", "FFL", "NESTLE", "SHEP", "MUREB", "RMPL"],
    "Auto": ["INDU", "HCAR", "SAZEW", "MTL", "THALL", "GHNI", "GHGL"],
    "Pharma": ["SEARL", "ABOT", "GLAXO", "HALEON", "FEROZ"],
    "Textile": ["ILP", "NML", "KTML", "GATM", "FML", "CRTM"],
    "Misc": ["PAEL", "TGL", "PIBTL", "PSSC", "HGFA"]
}

# Helper to get sector for a symbol
def get_sector(symbol):
    for sector, symbols in WATCHLIST_DATA.items():
        if symbol in symbols:
            return sector
    return "Others"

# Flatten for fetching
ALL_SYMBOLS = [sym for sector in WATCHLIST_DATA.values() for sym in sector]

async def fetch_single_stock(session, symbol):
    url = f"https://dps.psx.com.pk/timeseries/int/{symbol}"
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        async with session.get(url, headers=headers, timeout=5) as response:
            if response.status == 200:
                data = await response.json()
                if 'data' in data and len(data['data']) > 0:
                    graph_points = data['data'][::-1]
                    current_price = graph_points[-1][1]
                    open_price = graph_points[0][1]
                    change = current_price - open_price
                    change_percent = (change / open_price) * 100 if open_price > 0 else 0
                    
                    return {
                        "symbol": symbol,
                        "sector": get_sector(symbol), # <--- NEW FIELD
                        "price": current_price,
                        "change": round(change, 2),
                        "change_percent": round(change_percent, 2),
                        "volume": graph_points[-1][2],
                        "graph_data": graph_points,
                        "status": "ok"
                    }
    except:
        return None
    return None

@router.get("/stocks")
async def get_dashboard(symbols: str = Query(None)):
    # 1. Determine which symbols to fetch
    if symbols:
        needed_symbols = symbols.split(",")
    else:
        needed_symbols = ALL_SYMBOLS.copy() # <--- Use the new big list

    final_results = []
    
    async with aiohttp.ClientSession() as session:
        # Retry Loop (Same as before)
        for attempt in range(3):
            if not needed_symbols: break 
            
            tasks = [fetch_single_stock(session, sym) for sym in needed_symbols]
            results = await asyncio.gather(*tasks)
            
            new_successes = [r for r in results if r]
            final_results.extend(new_successes)
            needed_symbols = [s for s, r in zip(needed_symbols, results) if not r]
            
            if needed_symbols: await asyncio.sleep(1)

        # Fallback for failed stocks
        for symbol in needed_symbols:
            final_results.append({
                "symbol": symbol,
                "sector": get_sector(symbol),
                "price": 0.00, "change": 0.00, "change_percent": 0.00, 
                "volume": 0, "graph_data": [], "status": "error"
            })

    final_results.sort(key=lambda x: x['symbol'])
    return final_results