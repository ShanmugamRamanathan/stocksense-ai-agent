"""
Hybrid duplicate detection:
- JSON storage (news_history.json)
- SentenceTransformer embeddings
"""

import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class DuplicateDetector:
    def __init__(self, history_path: str = "data/news_history.json", threshold: float = 0.82):
        self.history_path = Path(history_path)
        self.threshold = threshold  # Now configurable (default 82%)
        self.history = self._load_history()
        
        # Load model with error handling
        try:
            print("🔄 Loading sentence transformer model (first time may take 30s)...")
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            print("✅ Model loaded")
        except Exception as e:
            print(f"❌ Failed to load embedding model: {e}")
            raise

    def _load_history(self) -> dict:
        if not self.history_path.exists():
            return {
                "stocks": {}, 
                "metadata": {
                    "last_updated": None, 
                    "total_news": 0, 
                    "version": "1.0"
                }
            }
        try:
            with self.history_path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  Corrupted history file, creating fresh: {e}")
            return {
                "stocks": {}, 
                "metadata": {
                    "last_updated": None, 
                    "total_news": 0, 
                    "version": "1.0"
                }
            }

    def _save_history(self) -> None:
        self.history["metadata"]["last_updated"] = datetime.now().isoformat()
        total = sum(len(v) for v in self.history["stocks"].values())
        self.history["metadata"]["total_news"] = total
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with self.history_path.open("w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Failed to save history: {e}")

    def _clean_old(self, days: int = 7) -> None:
        """Remove news older than N days"""
        cutoff = datetime.now() - timedelta(days=days)
        cutoff_iso = cutoff.isoformat()
        
        cleaned_count = 0
        for symbol, items in list(self.history["stocks"].items()):
            original_count = len(items)
            filtered = [n for n in items if n.get("timestamp", "") > cutoff_iso]
            self.history["stocks"][symbol] = filtered
            cleaned_count += (original_count - len(filtered))
        
        if cleaned_count > 0:
            print(f"🧹 Cleaned {cleaned_count} old news items (older than {days} days)")

    def is_duplicate(self, title: str, text: str, symbol: str) -> bool:
        """
        Check if news is duplicate for this stock.
        
        Args:
            title: News headline
            text: News content
            symbol: Stock ticker (e.g. RELIANCE.NS)
        
        Returns:
            bool: True if duplicate
        """
        news_id = hashlib.md5(title.lower().encode("utf-8")).hexdigest()

        if symbol not in self.history["stocks"]:
            self.history["stocks"][symbol] = []
            return False

        # Quick exact match check (fast)
        for n in self.history["stocks"][symbol]:
            if n.get("id") == news_id:
                print(f"   📋 Exact duplicate: {title[:50]}...")
                return True

        # Semantic similarity check (slower but catches paraphrases)
        news_emb = self.model.encode(text)
        
        for n in self.history["stocks"][symbol]:
            emb = n.get("embedding")
            if not emb:
                continue
            
            sim = cosine_similarity([news_emb], [emb])[0][0]
            
            if sim >= self.threshold:
                print(f"   📋 Similar duplicate: {title[:50]}... ({sim*100:.1f}% match)")
                return True

        return False

    def add_news(self, title: str, text: str, symbol: str, url: str) -> None:
        """
        Add news to history.
        
        Args:
            title: News headline
            text: News content
            symbol: Stock ticker
            url: News source URL
        """
        news_id = hashlib.md5(title.lower().encode("utf-8")).hexdigest()
        emb = self.model.encode(text).tolist()
        
        entry = {
            "id": news_id,
            "title": title,
            "embedding": emb,
            "url": url,
            "timestamp": datetime.now().isoformat(),
        }
        
        if symbol not in self.history["stocks"]:
            self.history["stocks"][symbol] = []
        
        self.history["stocks"][symbol].append(entry)
        self._clean_old(days=7)
        self._save_history()

    def stats(self) -> dict:
        """Get statistics about tracked news"""
        total_news = sum(len(v) for v in self.history["stocks"].values())
        return {
            "stocks_tracked": len(self.history["stocks"]),
            "total_news": total_news,
            "last_updated": self.history["metadata"].get("last_updated"),
        }
    
    def get_stock_news_count(self, symbol: str) -> int:
        """Get count of stored news for a specific stock"""
        return len(self.history["stocks"].get(symbol, []))