"""
Stock Price Fetcher - NSE India with Gzip Handling
"""

import requests
from datetime import datetime, timedelta
from typing import Dict, Optional
import time
import json
import gzip


class PriceFetcher:
    def __init__(self):
        """Initialize price fetcher"""
        self.last_request_time = 0
        self.min_delay = 2.0
        self.cookies_initialized = False
        
        # NSE session - minimal headers, let requests handle compression
        self.nse_session = requests.Session()
        self.nse_session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Connection': 'keep-alive',
        })
    
    def _rate_limit(self):
        """Ensure minimum delay between requests"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_delay:
            sleep_time = self.min_delay - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _init_nse_session(self):
        """Initialize NSE session with cookies"""
        if self.cookies_initialized:
            return
        
        try:
            self.nse_session.get('https://www.nseindia.com', timeout=10)
            time.sleep(1)
            self.cookies_initialized = True
        except:
            pass
    
    def get_price(self, symbol: str) -> Optional[Dict]:
        """
        Get current stock price from NSE India
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE.NS", "TCS.NS")
        
        Returns:
            Dict with price info or None if failed
        """
        try:
            self._rate_limit()
            self._init_nse_session()
            
            # Remove .NS/.BO suffix
            clean_symbol = symbol.replace('.NS', '').replace('.BO', '').upper()
            
            # Add referer
            headers = {
                'Referer': f'https://www.nseindia.com/get-quotes/equity?symbol={clean_symbol}'
            }
            
            # Fetch quote
            url = f"https://www.nseindia.com/api/quote-equity?symbol={clean_symbol}"
            response = self.nse_session.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                print(f"⚠️  {symbol}: HTTP {response.status_code}")
                return None
            
            # Handle potential gzip compression manually
            content = response.content
            
            # Try to detect if content is gzipped
            if content[:2] == b'\x1f\x8b':  # Gzip magic number
                try:
                    content = gzip.decompress(content)
                except:
                    pass
            
            # Parse JSON
            try:
                text = content.decode('utf-8')
                data = json.loads(text)
            except Exception as e:
                print(f"⚠️  {symbol}: Cannot parse response - {e}")
                return None
            
            # Extract price info
            price_info = data.get('priceInfo')
            if not price_info:
                print(f"⚠️  {symbol}: No priceInfo in response")
                return None
            
            current_price = price_info.get('lastPrice')
            if not current_price:
                print(f"⚠️  {symbol}: No lastPrice found")
                return None
            
            prev_close = price_info.get('previousClose', current_price)
            change = price_info.get('change', 0)
            change_pct = price_info.get('pChange', 0)
            
            # Volume
            volume = 0
            pre_open = data.get('preOpenMarket', {})
            if pre_open:
                volume = pre_open.get('totalTradedVolume', 0)
            
            return {
                'symbol': symbol,
                'price': round(float(current_price), 2),
                'prev_close': round(float(prev_close), 2),
                'change': round(float(change), 2),
                'change_pct': round(float(change_pct), 2),
                'volume': int(volume) if volume else 0,
                'market_cap': 0,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ {symbol}: {type(e).__name__}: {str(e)[:80]}")
            return None
    
    def get_historical(self, symbol: str, days: int = 30) -> Optional[Dict]:
        """Historical data not implemented for NSE (complex API)"""
        print(f"ℹ️  {symbol}: Historical data not implemented yet")
        return None


# Global instance
_price_fetcher = None

def get_price_fetcher() -> PriceFetcher:
    """Get or create price fetcher singleton"""
    global _price_fetcher
    if _price_fetcher is None:
        _price_fetcher = PriceFetcher()
    return _price_fetcher