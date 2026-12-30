import os
import requests
from typing import List, Dict
from dotenv import load_dotenv

class TelegramBot:
    def __init__(self):
        load_dotenv()
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        self.enabled = bool(self.token and self.chat_id)
        
        if not self.enabled:
            print("   ⚠️  Telegram credentials missing in .env")

    def send_message(self, message: str):
        """Send a raw text message"""
        if not self.enabled:
            return False
            
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True # Keeps the chat clean (no big image cards)
        }
        
        try:
            resp = requests.post(url, json=payload, timeout=10)
            if resp.status_code != 200:
                print(f"   ⚠️  Telegram API error: {resp.status_code} - {resp.text}")
                return False
            return True
        except Exception as e:
            print(f"   ⚠️  Telegram connection failed: {e}")
            return False

    def send_daily_report(self, market_summary: str, stocks: List[Dict]):
        """Format and send the daily analysis report with hyperlinks"""
        if not self.enabled or not stocks:
            return

        # 1. Header with Market Summary
        msg = f"<b>📊 StockSense AI Daily</b>\n\n"
        msg += f"<i>{market_summary}</i>\n\n"
        
        # 2. Top Picks (Limit to top 5)
        msg += "<b>🚀 Top Analysis:</b>\n"
        
        for stock in stocks[:5]:
            symbol = stock['symbol'].replace('.NS', '')
            sentiment = stock['sentiment'].upper()
            
            # Extract first news URL if available
            news_url = stock['news'][0].get('url', '') if stock.get('news') else ''
            
            # Icon based on sentiment
            icon = "🟢" if "BULL" in sentiment else "🔴" if "BEAR" in sentiment else "⚪"
            
            # Create Hyperlink: If URL exists, make the Symbol clickable
            if news_url:
                header = f"<a href='{news_url}'><b>{symbol}</b></a>"
            else:
                header = f"<b>{symbol}</b>"

            msg += f"\n{icon} {header} ({sentiment})\n"
            msg += f"   └ {stock['reasoning']}\n"
            
        msg += "\n<pre>Check your email for full report.</pre>"

        # 3. Send
        if self.send_message(msg):
            print("   ✅ Notification sent")
        else:
            print("   ❌ Notification failed")

# Global instance pattern
_bot_instance = None

def get_telegram_bot():
    global _bot_instance
    if _bot_instance is None:
        _bot_instance = TelegramBot()
    return _bot_instance