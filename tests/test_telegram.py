import requests
import os
from dotenv import load_dotenv

# Load credentials
load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

print(f"Token: {TOKEN[:5]}..." if TOKEN else "❌ Token Missing")
print(f"Chat ID: {CHAT_ID}" if CHAT_ID else "❌ Chat ID Missing")

if TOKEN and CHAT_ID:
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": "🚀 StockSense AI: Telegram connection successful!",
        "parse_mode": "HTML"
    }
    
    try:
        resp = requests.post(url, json=payload)
        if resp.status_code == 200:
            print("\n✅ Success! Check your Telegram app.")
        else:
            print(f"\n❌ Failed (Status {resp.status_code}): {resp.text}")
    except Exception as e:
        print(f"\n❌ Connection Error: {e}")