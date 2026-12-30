"""
Comprehensive News Fetcher Tests
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.news_fetcher import get_news_fetcher

print("=" * 70)
print("🧪 COMPREHENSIVE NEWS FETCHER TESTS")
print("=" * 70)

fetcher = get_news_fetcher()

# Test 1: Verify HTML stripping
print("\n[Test 1/5] HTML Stripping...")
html_text = '<img alt="Test" border="0" /> Reliance Industries announces'
clean = fetcher._strip_html(html_text)
print(f"   Input:  {html_text[:50]}")
print(f"   Output: {clean}")
assert 'img' not in clean.lower(), "HTML tags not stripped!"
assert 'reliance' in clean.lower(), "Content lost!"
print("   ✅ HTML stripping works")

# Test 2: Keyword matching accuracy
print("\n[Test 2/5] Keyword Matching...")

test_cases = [
    ("Reliance Industries Q3 results", "RELIANCE.NS", True),
    ("RIL announces new project", "RELIANCE.NS", True),
    ("HDFC Bank Q3 results", "RELIANCE.NS", False),
    ("TCS wins new deal", "TCS.NS", True),
    ("Tata Consultancy revenue up", "TCS.NS", True),
    ("Infosys Q3 results", "TCS.NS", False),
]

for text, symbol, should_match in test_cases:
    keywords = fetcher._get_company_keywords(symbol)
    matched = fetcher._matches_keywords(text, keywords)
    
    status = "✅" if matched == should_match else "❌"
    print(f"   {status} '{text[:40]}' | {symbol} | Expected: {should_match}, Got: {matched}")
    
    if matched != should_match:
        print(f"      ⚠️  MISMATCH! Keywords: {keywords}")

# Test 3: No false positives from common words
print("\n[Test 3/5] False Positive Check...")

false_positive_tests = [
    ("Market sentiment remains positive", "RELIANCE.NS"),
    ("Banking sector outlook", "TCS.NS"),
    ("IT services demand grows", "RELIANCE.NS"),
]

for text, symbol in false_positive_tests:
    keywords = fetcher._get_company_keywords(symbol)
    matched = fetcher._matches_keywords(text, keywords)
    
    if matched:
        print(f"   ❌ False positive: '{text}' matched {symbol}")
        print(f"      Keywords: {keywords}")
    else:
        print(f"   ✅ Correctly rejected: '{text}' for {symbol}")

# Test 4: Real RSS feed test with multiple stocks
print("\n[Test 4/5] Real RSS Feed Test (5 stocks)...")

test_stocks = [
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "WIPRO.NS"
]

results = {}
for symbol in test_stocks:
    news = fetcher.get_news_for_stock(symbol, limit=3, include_market_fallback=False)
    results[symbol] = len(news)
    
    # Verify news is actually about the stock
    for article in news:
        keywords = fetcher._get_company_keywords(symbol)
        full_text = article['title'] + ' ' + article['description']
        
        if not fetcher._matches_keywords(full_text, keywords):
            print(f"   ❌ {symbol}: Article doesn't match keywords!")
            print(f"      Title: {article['title'][:50]}")

print(f"\n   Results:")
for symbol, count in results.items():
    print(f"   {symbol}: {count} articles")

total_news = sum(results.values())
print(f"\n   Total articles: {total_news}")

if total_news == 0:
    print("   ⚠️  WARNING: No stock-specific news found in any feed")
    print("   This might be normal if RSS feeds don't have recent mentions")
elif total_news < 3:
    print("   ⚠️  Low news volume - RSS feeds may have limited coverage")
else:
    print("   ✅ Good news coverage")

# Test 5: Market fallback
print("\n[Test 5/5] Market News Fallback...")

market_news = fetcher.get_generic_market_news(limit=5)
print(f"   Found {len(market_news)} market news articles")

if market_news:
    print(f"   ✅ Fallback works")
    print(f"\n   Sample headlines:")
    for i, article in enumerate(market_news[:3], 1):
        print(f"   {i}. {article['title'][:60]}")
else:
    print(f"   ❌ Fallback failed")

print("\n" + "=" * 70)
print("✅ COMPREHENSIVE TESTS COMPLETE")
print("=" * 70)