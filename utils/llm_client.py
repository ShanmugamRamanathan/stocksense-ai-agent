import os
import time
import random
import google.generativeai as genai
from dotenv import load_dotenv

class LLMClient:
    def __init__(self, provider="gemini"):
        load_dotenv()
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("❌ GEMINI_API_KEY not found in .env")
        
        # Configure the Google SDK
        genai.configure(api_key=self.api_key)
        
        # VALID MODELS LIST
        # 1. gemini-2.5-flash: Your primary choice (Fast & Smart)
        # 2. gemini-2.0-flash: Stable backup
        self.models_to_try = [
            "gemini-2.5-flash",
            "gemini-2.0-flash"
        ]
        
        self.current_model_name = self.models_to_try[0]
        self.model = genai.GenerativeModel(self.current_model_name)
        
        print(f"   ✅ LLM Client initialized (Primary: {self.current_model_name})")

    def _switch_model(self):
        """Switch to the next available model if the current one fails"""
        try:
            current_index = self.models_to_try.index(self.current_model_name)
            next_index = current_index + 1
            
            if next_index < len(self.models_to_try):
                self.current_model_name = self.models_to_try[next_index]
                self.model = genai.GenerativeModel(self.current_model_name)
                print(f"   ⚠️  Switching to fallback model: {self.current_model_name}")
                return True
        except ValueError:
            pass
        return False

    def chat(self, messages, temperature=0.1, max_tokens=8192):
        """
        Sends a message with 3 Retries per model
        """
        if isinstance(messages, list):
            prompt = messages[-1]['content']
        else:
            prompt = messages
        
        # Retry Config (As requested: 3 tries)
        max_retries = 3 
        base_delay = 2  
        
        for attempt in range(max_retries):
            try:
                # Generate content
                response = self.model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=temperature,
                        max_output_tokens=max_tokens
                    )
                )
                
                if response.text:
                    return response.text
                return ""

            except Exception as e:
                error_str = str(e)
                # Check for "Overloaded" (503) or "Rate Limit" (429)
                is_busy = "503" in error_str or "429" in error_str or "overloaded" in error_str.lower()
                
                # Check for "Not Found" (404) - e.g. if model doesn't exist
                is_not_found = "404" in error_str or "not found" in error_str.lower()

                if is_not_found:
                    print(f"   ❌ Model {self.current_model_name} not found (404). Switching...")
                    if self._switch_model():
                        attempt = 0 
                        continue
                    else:
                        raise e

                if is_busy:
                    # If it's the last attempt, try switching models instead of failing
                    if attempt == max_retries - 1:
                        print(f"   ⚠️  Max retries reached for {self.current_model_name}. Switching...")
                        if self._switch_model():
                            attempt = 0
                            continue
                    
                    # Otherwise, wait and retry
                    delay = base_delay * (2 ** attempt) + random.uniform(0, 1)
                    print(f"   ⏳ API Busy ({self.current_model_name}). Retrying in {delay:.1f}s... (Attempt {attempt+1}/{max_retries})")
                    time.sleep(delay)
                        
                else:
                    print(f"   ❌ Critical LLM Error: {e}")
                    raise e
        
        print("   ❌ All retries failed.")
        raise Exception("Gemini API overloaded after multiple attempts")

    def analyze_sentiment(self, text):
        """Quick helper for sentiment analysis"""
        safe_text = text[:30000] 
        prompt = f"Analyze the sentiment. Return ONLY: BULLISH, BEARISH, or NEUTRAL.\nText: {safe_text}"
        try:
            return self.chat(prompt).strip()
        except:
            return "NEUTRAL"

_llm_client = None

def get_llm_client(provider="gemini"):
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient(provider)
    return _llm_client