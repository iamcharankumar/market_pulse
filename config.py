import os

# Your NSE watch list - CHANGE THESE to your actual stocks
WATCH_LIST = [
    {"symbol": "TCS", "name": "Tata Consultancy Services", "sector": "IT"},
    {"symbol": "ITC", "name": "ITC Limited", "sector": "FMCG"},
    {"symbol": "HDFCBANK", "name": "HDFC Bank Limited", "sector": "Banking"},
    {"symbol": "WIPRO", "name": "Wipro Limited", "sector": "IT"},
    {"symbol": "SOUTHBANK", "name": "South Indian Bank Limited", "sector": "Banking"},
]

# News keywords that matter to YOU
# (This makes it dynamic - when war ends, just change these)
NEWS_KEYWORDS = [
    "iran israel war impact on india",
    "ukraine russia war impact on india",
    "war in middle east impact on india",
    "crude oil price india",
    "nifty outlook",
    "foreign institutional investors fii",
    "rupee vs dollar",
    "defense stocks india",
    "gulf impact indian economy",
]

# OpenAI model (cheap & good for analysis)
GPT_MODEL = "gpt-3.5-turbo"  # We'll use this initially, can upgrade later

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Run times (24-hour format)
SCHEDULE_TIMES = [
    "08:30",  # Pre-market
    "11:00",  # Post-open
    "14:30",  # Pre-close
    "16:30",  # Post-close
]
