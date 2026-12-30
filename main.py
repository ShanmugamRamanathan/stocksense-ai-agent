"""
StockSense AI - Main Application (FINAL PRODUCTION VERSION)
Includes: News Fetching, Price Context Injection, Deduplication, Email & Telegram Reports
"""

import json
import os
import re
from datetime import datetime
from typing import List, Dict
from agents.price_fetcher import get_price_fetcher
from agents.news_fetcher import get_news_fetcher
from utils.llm_client import get_llm_client
from utils.dedup import DuplicateDetector
from utils.email_sender import get_email_sender
from utils.telegram_bot import get_telegram_bot
from utils.report_generator import generate_html_report


def load_config(filepath: str) -> Dict:
    """Load JSON configuration file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Config file not found: {filepath}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in {filepath}: {e}")
        return None


def deduplicate_news(news_list: List[Dict], symbol: str, detector: DuplicateDetector) -> List[Dict]:
    """Remove duplicate news using your existing DuplicateDetector"""
    unique_news = []
    
    for news in news_list:
        title = news.get('title', '')
        description = news.get('description', '')
        url = news.get('url', '')
        
        full_text = f"{title} {description}"
        
        if not detector.is_duplicate(title, full_text, symbol):
            unique_news.append(news)
            detector.add_news(title, full_text, symbol, url)
    
    return unique_news


def analyze_stocks_batch(stocks_with_news: List[Dict], llm: any) -> List[Dict]:
    """
    Analyze stocks using strict Ticker-based mapping + Price Context.
    """
    if not stocks_with_news:
        return []

    print(f"\n🤖 Batch analyzing {len(stocks_with_news)} stocks (with price context)...")

    # 1. Create a lookup map for strict O(1) retrieval
    stock_map = {stock['symbol']: stock for stock in stocks_with_news}

    # 2. Build Prompt with explicit TICKER keys and PRICE CONTEXT
    batch_prompt = """Analyze the following stocks based on the provided news and price action.
    
    CRITICAL OUTPUT INSTRUCTION:
    1. You must return ONE line per stock.
    2. Format strictly as: TICKER|SENTIMENT|PREDICTION|CONFIDENCE|SUMMARY
    3. TICKER: You must copy the exact 'TICKER' provided below.
    4. SENTIMENT: 'BULLISH', 'BEARISH', or 'NEUTRAL'.
    5. PREDICTION: 'UP', 'DOWN', or 'SIDEWAYS'.
    6. CONFIDENCE: Integer 0-100.
    7. SUMMARY: Crisp 15-word insight.
    
    CONTEXT GUIDELINES:
    - If news is positive but price is down, consider it 'Priced In' or 'Profit Booking'.
    - If news is negative but price is up, consider it 'Resilient' or 'Market Ignoring Bad News'.
    
    INPUT DATA:
    """

    for stock in stocks_with_news:
        symbol = stock['symbol']
        
        # Format Price String
        price_str = "Price Unavailable"
        if stock.get('price'):
            price_str = f"₹{stock['price']} ({stock['change_pct']:+.2f}%)"
            
        # We explicitly bind the symbol and price to the context
        batch_prompt += f"\n--- STOCK DATA ---\nTICKER: {symbol}\nNAME: {stock['name']}\nMARKET DATA: {price_str}\n"
        
        # Add News
        for i, article in enumerate(stock['news'][:3], 1):
            batch_prompt += f"NEWS {i}: {article.get('title', '')} - {article.get('description', '')[:200]}\n"

    batch_prompt += "\n\nGenerate the report in the requested pipe-delimited format:"

    # 3. Call API
    try:
        response = llm.chat(
            messages=[{"role": "user", "content": batch_prompt}],
            temperature=0.1, 
            max_tokens=8192
        )
        print(f"   ✅ Batch analysis complete")

    except Exception as e:
        print(f"   ❌ API call failed: {e}")
        return [] 

    # 4. Parse Response (Strict Key Matching)
    results = []
    
    lines = [line.strip() for line in response.strip().split('\n') if "|" in line]
    
    for line in lines:
        try:
            parts = [p.strip() for p in line.split('|')]
            if len(parts) < 5: 
                continue

            ticker_key = parts[0] 
            
            # Strict lookup
            original_stock = stock_map.get(ticker_key)
            
            if original_stock:
                try:
                    score = int(''.join(filter(str.isdigit, parts[3])))
                except:
                    score = 50

                result_entry = {
                    'symbol': original_stock['symbol'],
                    'name': original_stock['name'],
                    'sector': original_stock['sector'],
                    'sentiment': parts[1].title(),
                    'prediction': parts[2].title(),
                    'confidence': score,
                    'reasoning': parts[4],
                    'news': original_stock['news'][:3],
                    # Pass price data through for potential future display
                    'price': original_stock.get('price', 0),
                    'change_pct': original_stock.get('change_pct', 0)
                }
                
                results.append(result_entry)
                
                # Console Output
                print(f"   ✓ {original_stock['symbol']}: {result_entry['sentiment']} | {result_entry['prediction']} | {result_entry['reasoning']}")
                
                del stock_map[ticker_key]
                
        except Exception as e:
            print(f"   ⚠️ Parsing Error on line: {line} -> {e}")
            continue

    # 5. Handle Missing Stocks
    for missing_symbol, stock in stock_map.items():
        print(f"   ⚠️  {missing_symbol}: Missing from LLM response, adding default.")
        
        summary = "Insufficient analysis data available."
        if stock['news']:
            summary = stock['news'][0].get('title', '')[:80]

        results.append({
            'symbol': stock['symbol'],
            'name': stock['name'],
            'sector': stock['sector'],
            'sentiment': 'Neutral',
            'prediction': 'Sideways',
            'confidence': 0,
            'reasoning': summary,
            'news': stock['news'][:3],
            'price': stock.get('price', 0),
            'change_pct': stock.get('change_pct', 0)
        })

    return results


def main():
    """Main execution function"""
    
    print("\n" + "="*80)
    print("📊 STOCKSENSE AI - Daily Report Generator (PRO VERSION)".center(80))
    print(f"{datetime.now().strftime('%B %d, %Y - %I:%M %p IST')}".center(80))
    print("="*80 + "\n")

    # Optional: Weekend Check
    if datetime.now().weekday() >= 6: # Sunday
         print("⚠️  Today is Sunday. Markets are likely closed, but news will be fetched.")
    
    # Load configurations
    print("📁 Loading configurations...")
    portfolio_config = load_config('config/portfolio.json')
    watchlist_config = load_config('config/watchlist.json')
    
    if not portfolio_config or not watchlist_config:
        print("❌ Failed to load configurations. Exiting.")
        return
    
    # Initialize services
    print("🔧 Initializing services...")
    try:
        price_fetcher = get_price_fetcher()
        news_fetcher = get_news_fetcher()
        llm = get_llm_client(provider="gemini")
        dedup_detector = DuplicateDetector(history_path="data/news_history.json", threshold=0.82)
        email_sender = get_email_sender()
        telegram_bot = get_telegram_bot()
        
        stats = dedup_detector.stats()
        print(f"   📋 Duplicate detector: {stats['total_news']} news tracked")
        
    except Exception as e:
        print(f"❌ Service initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Helper to process stock list
    def process_stock_list(stock_list, list_name):
        processed_stocks = []
        print(f"\n" + "-"*80)
        print(f"💼 FETCHING {list_name} NEWS & PRICES")
        print("-"*80 + "\n")
        
        for stock in stock_list:
            symbol = stock['symbol']
            name = stock['name']
            
            if stock.get('quantity', 0) == 0 and list_name == "PORTFOLIO":
                 # Skip 0 quantity only if it's strictly a portfolio check
                 # (If user put 0 qty in portfolio json, they likely sold it)
                print(f"⏭️  Skipping {symbol} (no holdings)")
                continue

            print(f"🔎 {symbol}...", end=" ", flush=True)
            
            # 1. Fetch News
            news = news_fetcher.get_news_for_stock(symbol, limit=15)
            
            # 2. Fetch Price (NEW)
            price_data = price_fetcher.get_price(symbol)
            current_price = price_data['price'] if price_data else 0.0
            change_pct = price_data['change_pct'] if price_data else 0.0
            price_display = f"₹{current_price} ({change_pct:+.2f}%)" if price_data else "Price N/A"

            print(f"[{price_display}] -> {len(news)} articles", end=" ")

            if not news:
                print("⚠️ No news")
                continue
            
            unique_news = deduplicate_news(news, symbol, dedup_detector)
            print(f"-> {len(unique_news)} unique ✅")
            
            if not unique_news:
                continue
            
            # Add to list with PRICE DATA
            stock_data = stock.copy()
            stock_data['news'] = unique_news
            stock_data['price'] = current_price
            stock_data['change_pct'] = change_pct
            processed_stocks.append(stock_data)
            
        return processed_stocks

    # Collect Data
    portfolio_stocks = portfolio_config.get('stocks', [])
    portfolio_stocks_with_news = process_stock_list(portfolio_stocks, "PORTFOLIO")
    
    watchlist_stocks = watchlist_config.get('stocks', [])
    watchlist_stocks_with_news = process_stock_list(watchlist_stocks, "WATCHLIST")
    
    # Batch AI analysis
    print("\n" + "-"*80)
    print("🤖 AI ANALYSIS (BATCH MODE)")
    print("-"*80)
    
    total_stocks = len(portfolio_stocks_with_news) + len(watchlist_stocks_with_news)
    
    if total_stocks == 0:
        print("⚠️  No stocks with news to analyze")
        market_summary = "No analysis available today due to lack of recent news."
        portfolio_analysis = []
        watchlist_analysis = []
    else:
        if portfolio_stocks_with_news:
            portfolio_analysis = analyze_stocks_batch(portfolio_stocks_with_news, llm)
        else:
            portfolio_analysis = []
        
        if watchlist_stocks_with_news:
            watchlist_analysis = analyze_stocks_batch(watchlist_stocks_with_news, llm)
        else:
            watchlist_analysis = []
        
        # Market summary
        print("\n" + "-"*80)
        print("🎯 GENERATING MARKET SUMMARY")
        print("-"*80 + "\n")
        
        bullish = sum(1 for s in portfolio_analysis + watchlist_analysis if s['sentiment'] == 'Bullish')
        bearish = sum(1 for s in portfolio_analysis + watchlist_analysis if s['sentiment'] == 'Bearish')
        
        market_summary = f"Analyzed {total_stocks} stocks. Found {bullish} Bullish and {bearish} Bearish signals."
        
        if bullish > bearish:
            market_summary += " Market sentiment leans positive."
        elif bearish > bullish:
            market_summary += " Market sentiment leans negative."
        else:
            market_summary += " Market sentiment is balanced."
        
        print(market_summary)
    
    # Send reports
    if total_stocks > 0:
        print("\n" + "-"*80)
        print("📧 GENERATING EMAIL REPORT")
        print("-"*80 + "\n")
        
        html_report = generate_html_report(portfolio_analysis, watchlist_analysis, market_summary)
        email_sender.send_daily_report(html_report)
        
        print("\n" + "-"*80)
        print("📱 SENDING TELEGRAM NOTIFICATION")
        print("-"*80 + "\n")
        
        all_stocks = portfolio_analysis + watchlist_analysis
        all_stocks.sort(key=lambda x: x['confidence'], reverse=True)
        telegram_bot.send_daily_report(market_summary, all_stocks)
    else:
        print("\n⚠️  Skipping email/telegram (no analysis to report)")
    
    # Save analysis
    print("\n" + "-"*80)
    print("💾 SAVING ANALYSIS")
    print("-"*80 + "\n")
    
    output = {
        'timestamp': datetime.now().isoformat(),
        'market_summary': market_summary,
        'portfolio': portfolio_analysis,
        'watchlist': watchlist_analysis
    }
    
    os.makedirs('data', exist_ok=True)
    output_file = f"data/analysis_{datetime.now().strftime('%Y%m%d')}.json"
    
    with open(output_file, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"✅ Analysis saved to {output_file}")
    print("\n✅ DAILY REPORT COMPLETE")

if __name__ == "__main__":
    main()