# StockSense AI

A daily news and insight agent for Indian stocks. It gathers news and prices for your portfolio and watchlist, removes repeats and sends a summary. **Not financial advice.**

## Architecture
```mermaid
flowchart LR
 C[Portfolio and watchlist] --> N[News and price fetchers]
 N --> D[Embedding deduplication]
 D --> L[Gemini batch analysis]
 L --> E[HTML email]
 L --> T[Telegram]
```

## Features
- News analysis with price context
- Duplicate detection with all-MiniLM-L6-v2 and cosine similarity (threshold 0.82)
- Falls back to a second Gemini model
- Optional daily GitHub Actions schedule

## Tech stack
Python, Google Gemini, Sentence-Transformers, BeautifulSoup, GitHub Actions

## Setup
```bash
git clone https://github.com/ShanmugamRamanathan/stocksense-ai-agent.git
cd stocksense-ai-agent
pip install -r requirements.txt
cp .env.example .env    # add keys
python main.py
```

## Configuration
Edit `config/portfolio.json` and `config/watchlist.json`; the included values are samples.

## Scheduling
Add the `.env.example` names as repository secrets, then uncomment `schedule` in `.github/workflows/daily_run.yml`. Keep real holdings in a private repo.

## Limitations and next steps
- Depends on third-party news and price sources
- Analysis quality has not been measured against actual price moves
- The public copy does not save history between workflow runs
