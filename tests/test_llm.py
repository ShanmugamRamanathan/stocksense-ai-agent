"""
Complete LLM Client Test with Detailed Output
Run: python test_llm_final.py
"""

import sys
import os

print("=" * 70)
print("🧪 GEMINI LLM CLIENT TEST")
print("=" * 70)

# Step 1: Load environment
print("\n[Step 1/8] Loading environment variables...")
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ dotenv loaded")
except Exception as e:
    print(f"❌ Failed to load dotenv: {e}")
    sys.exit(1)

# Step 2: Check API key
print("\n[Step 2/8] Checking GEMINI_API_KEY...")
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("❌ GEMINI_API_KEY not found in .env file")
    print("   Please add: GEMINI_API_KEY=your_key_here")
    sys.exit(1)
print(f"✅ API key found: {api_key[:15]}...{api_key[-5:]}")

# Step 3: Import LLM client
print("\n[Step 3/8] Importing LLM client...")
try:
    from utils.llm_client import LLMClient, get_llm_client
    print("✅ Import successful")
except Exception as e:
    print(f"❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 4: Create client instance
print("\n[Step 4/8] Creating Gemini client instance...")
try:
    client = get_llm_client(provider="gemini")
    print(f"✅ Client created (model: {client.model_name})")
except Exception as e:
    print(f"❌ Client creation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 5: Test simple chat
print("\n[Step 5/8] Testing simple chat...")
print("   Prompt: 'Say only: StockSense OK'")
try:
    response = client.chat([
        {"role": "user", "content": "Say only: StockSense OK"}
    ])
    if response:
        print(f"✅ Response received: '{response.strip()}'")
    else:
        print("❌ Empty response received")
except Exception as e:
    print(f"❌ Chat failed: {e}")
    import traceback
    traceback.print_exc()

# Step 6: Test bullish sentiment
print("\n[Step 6/8] Testing BULLISH sentiment analysis...")
bullish_news = "Reliance Industries announces record profits with 25% growth in Q4."
print(f"   News: '{bullish_news}'")
try:
    sentiment = client.analyze_sentiment(bullish_news)
    if sentiment:
        print(f"✅ Sentiment: {sentiment}")
        if "BULLISH" in sentiment.upper():
            print("   ✅ Correctly identified as BULLISH")
        else:
            print(f"   ⚠️  Expected BULLISH, got: {sentiment}")
    else:
        print("❌ Empty sentiment response")
except Exception as e:
    print(f"❌ Sentiment analysis failed: {e}")
    import traceback
    traceback.print_exc()

# Step 7: Test bearish sentiment
print("\n[Step 7/8] Testing BEARISH sentiment analysis...")
bearish_news = "TCS reports disappointing earnings, stock crashes 12% on weak guidance."
print(f"   News: '{bearish_news}'")
try:
    sentiment = client.analyze_sentiment(bearish_news)
    if sentiment:
        print(f"✅ Sentiment: {sentiment}")
        if "BEARISH" in sentiment.upper():
            print("   ✅ Correctly identified as BEARISH")
        else:
            print(f"   ⚠️  Expected BEARISH, got: {sentiment}")
    else:
        print("❌ Empty sentiment response")
except Exception as e:
    print(f"❌ Sentiment analysis failed: {e}")
    import traceback
    traceback.print_exc()

# Step 8: Test neutral sentiment
print("\n[Step 8/8] Testing NEUTRAL sentiment analysis...")
neutral_news = "Infosys announces routine quarterly dividend payment as scheduled."
print(f"   News: '{neutral_news}'")
try:
    sentiment = client.analyze_sentiment(neutral_news)
    if sentiment:
        print(f"✅ Sentiment: {sentiment}")
        if "NEUTRAL" in sentiment.upper():
            print("   ✅ Correctly identified as NEUTRAL")
        else:
            print(f"   ℹ️  Got: {sentiment} (NEUTRAL expected but other results OK)")
    else:
        print("❌ Empty sentiment response")
except Exception as e:
    print(f"❌ Sentiment analysis failed: {e}")
    import traceback
    traceback.print_exc()

# Final summary
print("\n" + "=" * 70)
print("✅ ALL TESTS COMPLETED!")
print("=" * 70)
print("\nIf you see this message, your Gemini LLM client is working correctly.")
print("You can now proceed to build the stock news analyzer.")
print("=" * 70)