import feedparser
import urllib.parse

def get_google_news(symbol):
    # 1. Clean the symbol (Remove .PA for better search results)
    # "ENGRO.PA" -> "ENGRO"
    clean_symbol = symbol.replace(".PA", "")
    
    # 2. Build the Search Query
    # We ask for: "{SYMBOL} stock Pakistan business" to get relevant financial news
    query = f"{clean_symbol} stock Pakistan business"
    encoded_query = urllib.parse.quote(query)
    
    # 3. Google News RSS URL (Targeting Pakistan Region)
    rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-PK&gl=PK&ceid=PK:en"
    
    print(f"📡 Searching Google News for: '{query}'...\n")
    
    # 4. Parse the Feed
    feed = feedparser.parse(rss_url)
    
    if feed.entries:
        print(f"✅ Found {len(feed.entries)} articles. Here are the top 3:\n")
        for entry in feed.entries[:3]:
            print(f"📰 Title: {entry.title}")
            print(f"🔗 Link: {entry.link}")
            print(f"📅 Date: {entry.published}")
            print("-" * 50)
            
        # Return the combined text for the AI later
        return [entry.title for entry in feed.entries[:5]]
    else:
        print("❌ No news found.")
        return []

# --- TEST IT ---
if __name__ == "__main__":
    get_google_news("ENGRO.PA")