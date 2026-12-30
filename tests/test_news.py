"""
Test News Fetcher
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.news_fetcher import get_news_fetcher

print("=" * 70)
print("📰 NEWS FETCHER TEST")
print("=" * 70)

fetcher = get_news_fetcher()

# Test stocks
test_symbols = [
    "RELIANCE.NS",
    "TCS.NS"
]

print("\n[Test 1/2] Fetching news for individual stocks...\n")

for symbol in test_symbols:
    print(f"📊 {symbol}")
    news = fetcher.get_news_for_stock(symbol, limit=3)
    
    if news:
        print(f"   ✅ Found {len(news)} articles:\n")
        for i, article in enumerate(news, 1):
            print(f"   {i}. {article['title'][:60]}...")
            print(f"      Source: {article['source']}")
            print(f"      URL: {article['url'][:50]}...\n")
    else:
        print(f"   ⚠️  No news found\n")

print("\n[Test 2/2] Fetching news for multiple stocks...\n")

results = fetcher.get_news_for_multiple_stocks(test_symbols, limit_per_stock=2)

print(f"\n📊 Summary:")
for symbol, news_list in results.items():
    print(f"   {symbol}: {len(news_list)} articles")

print("\n" + "=" * 70)
print("✅ NEWS FETCHER TEST COMPLETE")
print("=" * 70)