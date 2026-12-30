import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.dedup import DuplicateDetector

def run_dedup_test():
    detector = DuplicateDetector(history_path="data/test_news_history.json")

    # Reset for test
    detector.history = {"stocks": {}, "metadata": {"last_updated": None, "total_news": 0, "version": "1.0"}}
    detector._save_history()

    symbol = "RELIANCE.NS"
    
    # Original news
    title1 = "Reliance announces $10 billion green energy investment"
    text1 = "Reliance Industries announced a $10 billion investment in green energy projects."
    url1 = "https://economictimes.com/news1"

    print("➕ Adding first news...")
    is_dup_1 = detector.is_duplicate(title1, text1, symbol)
    print(f"First check (expected False): {is_dup_1}")
    detector.add_news(title1, text1, symbol, url1)

    # Almost identical news (should be caught)
    title2 = "Reliance announces $10 billion green energy investment"  # Same title
    text2 = "Reliance Industries has announced a $10 billion investment in green energy projects."  # Very minor change
    url2 = "https://moneycontrol.com/news2"

    print("\n🔁 Checking duplicate with same title...")
    is_dup_2 = detector.is_duplicate(title2, text2, symbol)
    print(f"Second check (should be True): {is_dup_2}")
    
    # Different news (should NOT be duplicate)
    title3 = "Reliance Q3 results exceed expectations"
    text3 = "Reliance Industries posted strong Q3 results with revenue up 15%."
    url3 = "https://businessstandard.com/news3"
    
    print("\n🆕 Checking genuinely different news...")
    is_dup_3 = detector.is_duplicate(title3, text3, symbol)
    print(f"Third check (should be False): {is_dup_3}")
    
    if not is_dup_3:
        detector.add_news(title3, text3, symbol, url3)

    stats = detector.stats()
    print(f"\n📊 Stats: {stats}")
    print(f"   News for {symbol}: {detector.get_stock_news_count(symbol)}")


if __name__ == "__main__":
    run_dedup_test()