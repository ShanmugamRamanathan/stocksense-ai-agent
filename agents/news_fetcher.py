"""
News Fetcher - With HTML stripping & Warning Fixes
"""

import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import feedparser
from bs4 import BeautifulSoup, MarkupResemblesLocatorWarning
import time
import re
import warnings

# Suppress the specific BS4 warning
warnings.filterwarnings("ignore", category=MarkupResemblesLocatorWarning)

class NewsFetcher:
    def __init__(self):
        """Initialize news fetcher"""
        self.last_request_time = {}
        self.min_delay = 1.0
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def _rate_limit(self, source: str):
        """Rate limit per source"""
        current_time = time.time()
        last_time = self.last_request_time.get(source, 0)
        
        if current_time - last_time < self.min_delay:
            time.sleep(self.min_delay - (current_time - last_time))
        
        self.last_request_time[source] = time.time()
    
    def _strip_html(self, text: str) -> str:
        """Remove HTML tags from text safely"""
        if not text:
            return ""
            
        # Optimization: If no brackets, it's likely plain text already
        if '<' not in text and '>' not in text:
            return text

        try:
            soup = BeautifulSoup(text, 'html.parser')
            return soup.get_text(separator=' ', strip=True)
        except Exception:
            # Fallback: simple regex
            return re.sub(r'<[^>]+>', '', text)
    
    def _get_company_keywords(self, symbol: str) -> List[str]:
        """Get search keywords for a stock symbol"""
        keyword_map = {
            'RELIANCE': ['reliance industries', 'reliance ind', ' ril ', 'mukesh ambani'],
            'TCS': [' tcs ', 'tata consultancy'],
            'INFY': ['infosys'],
            'HDFCBANK': ['hdfc bank'],
            'ICICIBANK': ['icici bank'],
            'WIPRO': ['wipro'],
            'ITC': ['itc ltd', 'itc limited', ' itc '],
            'BAJFINANCE': ['bajaj finance'],
            'BHARTIARTL': ['bharti airtel', 'airtel'],
            'SBIN': [' sbi ', 'state bank of india'],
            # ADD THIS LINE:
            'LT': ['larsen & toubro', 'larsen and toubro', 'l&t'], 
        }
        
        clean = symbol.replace('.NS', '').replace('.BO', '').upper()
        return keyword_map.get(clean, [clean.lower()])
    
    def _matches_keywords(self, text: str, keywords: List[str]) -> bool:
        """Check if text contains any keyword (case-insensitive)"""
        # Strip HTML first
        clean_text = self._strip_html(text)
        text_lower = ' ' + clean_text.lower() + ' '
        
        for keyword in keywords:
            if keyword.lower() in text_lower:
                return True
        return False
    
    def get_rss_news(self, symbol: str, limit: int = 5) -> List[Dict]:
        """
        Fetch news from multiple RSS feeds
        """
        try:
            self._rate_limit('rss')
            
            keywords = self._get_company_keywords(symbol)
            
            # Multiple RSS feeds
            feeds = [
                "https://www.moneycontrol.com/rss/latestnews.xml",
                "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
                "https://www.business-standard.com/rss/markets-106.rss",
            ]
            
            news_items = []
            
            for feed_url in feeds:
                try:
                    feed = feedparser.parse(feed_url)
                    
                    for entry in feed.entries[:50]:
                        title = entry.get('title', '')
                        description = entry.get('description', '')
                        link = entry.get('link', '')
                        published = entry.get('published', '')
                        
                        # Check if any keyword matches (HTML will be stripped in function)
                        full_text = title + ' ' + description
                        
                        if self._matches_keywords(full_text, keywords):
                            # Extract source
                            if 'moneycontrol' in feed_url:
                                source = 'MoneyControl'
                            elif 'economictimes' in feed_url:
                                source = 'EconomicTimes'
                            elif 'business-standard' in feed_url:
                                source = 'BusinessStandard'
                            else:
                                source = 'RSS'
                            
                            # Clean description for storage
                            clean_desc = self._strip_html(description)
                            
                            news_items.append({
                                'title': title,
                                'description': clean_desc,
                                'url': link,
                                'published': published,
                                'source': source,
                                'symbol': symbol
                            })
                            
                            if len(news_items) >= limit:
                                return news_items
                
                except Exception as e:
                    continue
            
            return news_items
            
        except Exception as e:
            print(f"❌ RSS error for {symbol}: {e}")
            return []
    
    def get_generic_market_news(self, limit: int = 5) -> List[Dict]:
        """
        Get general Indian market news (fallback)
        """
        try:
            self._rate_limit('market')
            
            feed_url = "https://www.moneycontrol.com/rss/latestnews.xml"
            feed = feedparser.parse(feed_url)
            
            news_items = []
            for entry in feed.entries[:limit]:
                description = self._strip_html(entry.get('description', ''))
                
                news_items.append({
                    'title': entry.get('title', ''),
                    'description': description,
                    'url': entry.get('link', ''),
                    'published': entry.get('published', ''),
                    'source': 'MoneyControl',
                    'symbol': 'MARKET'
                })
            
            return news_items
            
        except Exception as e:
            print(f"❌ Market news error: {e}")
            return []
    
    def get_news_for_stock(self, symbol: str, limit: int = 10, include_market_fallback: bool = False) -> List[Dict]:
        """Get news for a stock"""
        stock_news = self.get_rss_news(symbol, limit=limit)
        
        if not stock_news and include_market_fallback:
            return self.get_generic_market_news(limit=limit)
        
        # Remove duplicates
        seen_titles = set()
        unique_news = []
        
        for item in stock_news:
            title = item['title'].lower().strip()
            if title not in seen_titles and len(title) > 10:
                seen_titles.add(title)
                unique_news.append(item)
        
        return unique_news[:limit]
    
    def get_news_for_multiple_stocks(self, symbols: List[str], limit_per_stock: int = 5, include_market_fallback: bool = True) -> Dict[str, List[Dict]]:
        """Get news for multiple stocks"""
        results = {}
        
        for symbol in symbols:
            print(f"📰 Fetching news for {symbol}...")
            news = self.get_news_for_stock(symbol, limit=limit_per_stock, include_market_fallback=include_market_fallback)
            results[symbol] = news
            
            if news and news[0].get('symbol') == 'MARKET':
                print(f"   ⚠️  No stock-specific news, using market news")
            
            print(f"   Found {len(news)} articles")
        
        return results


# Global instance
_news_fetcher = None

def get_news_fetcher() -> NewsFetcher:
    """Get or create news fetcher singleton"""
    global _news_fetcher
    if _news_fetcher is None:
        _news_fetcher = NewsFetcher()
    return _news_fetcher