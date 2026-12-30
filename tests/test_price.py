"""
Test Stock Price Fetcher
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.price_fetcher import get_price_fetcher

print("=" * 70)
print("📈 STOCK PRICE FETCHER TEST")
print("=" * 70)

fetcher = get_price_fetcher()

# Test stocks (Indian NSE)
test_symbols = [
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS"
]

print("\n[Test 1/2] Fetching current prices...\n")

for symbol in test_symbols:
    print(f"📊 {symbol}")
    data = fetcher.get_price(symbol)
    
    if data:
        print(f"   Price: ₹{data['price']}")
        print(f"   Change: ₹{data['change']} ({data['change_pct']:+.2f}%)")
        print(f"   Volume: {data['volume']:,}")
        print(f"   ✅ Success\n")
    else:
        print(f"   ❌ Failed\n")

print("\n[Test 2/2] Fetching 30-day historical data...\n")

symbol = "RELIANCE.NS"
print(f"📊 {symbol} (Last 30 days)")
hist = fetcher.get_historical(symbol, days=30)

if hist:
    print(f"   High: ₹{hist['high']}")
    print(f"   Low: ₹{hist['low']}")
    print(f"   Avg: ₹{hist['avg']}")
    print(f"   Volatility: ₹{hist['volatility']}")
    print(f"   ✅ Historical data retrieved\n")
else:
    print(f"   ❌ Failed\n")

print("=" * 70)
print("✅ PRICE FETCHER TEST COMPLETE")
print("=" * 70)