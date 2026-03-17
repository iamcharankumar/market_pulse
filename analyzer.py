# analyzer.py
import openai
import requests
from typing import List, Dict
from datetime import datetime


class MarketAnalyzer:
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        openai.api_key = api_key
        self.model = model

    def fetch_nse_prices(self, watch_list: List[Dict]) -> List[Dict]:
        """
        Fetch current prices for NSE stocks using Yahoo Finance (free, no API key)
        """
        prices = []

        for stock in watch_list:
            try:
                # Yahoo Finance format for NSE: SYMBOL.NS
                symbol = f"{stock['symbol']}.NS"
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"

                headers = {
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                }

                response = requests.get(url, headers=headers, timeout=10)
                data = response.json()

                # Extract price data
                result = data["chart"]["result"][0]
                meta = result["meta"]

                current_price = meta["regularMarketPrice"]
                prev_close = meta["previousClose"]
                change = current_price - prev_close
                change_percent = (change / prev_close) * 100

                # Get day's range
                if "regularMarketDayRange" in result:
                    day_range = result["regularMarketDayRange"]
                else:
                    day_range = "N/A"

                prices.append(
                    {
                        "symbol": stock["symbol"],
                        "name": stock["name"],
                        "sector": stock["sector"],
                        "current": round(current_price, 2),
                        "prev_close": round(prev_close, 2),
                        "change": round(change, 2),
                        "change_percent": round(change_percent, 2),
                        "day_range": day_range,
                    }
                )

            except Exception as e:
                prices.append(
                    {
                        "symbol": stock["symbol"],
                        "name": stock["name"],
                        "sector": stock["sector"],
                        "current": "N/A",
                        "change": "N/A",
                        "change_percent": "N/A",
                        "day_range": "N/A",
                        "error": str(e),
                    }
                )

        return prices

    def format_prices_for_display(self, prices: List[Dict]) -> str:
        """
        Format prices beautifully for console output
        """
        if not prices:
            return "📊 No price data available"

        text = "\n" + "=" * 50 + "\n"
        text += "📈 LIVE NSE STOCK PRICES\n"
        text += "=" * 50 + "\n"

        for p in prices:
            if p["current"] != "N/A":
                # Choose emoji based on price movement
                if p["change"] > 0:
                    emoji = "🟢"
                    movement = f"+{p['change']} (+{p['change_percent']}%)"
                elif p["change"] < 0:
                    emoji = "🔴"
                    movement = f"{p['change']} ({p['change_percent']}%)"
                else:
                    emoji = "⚪"
                    movement = f"{p['change']} (0.0%)"

                text += f"\n{emoji} {p['symbol']} - {p['name']}"
                text += f"\n   Current: ₹{p['current']}"
                text += f"\n   Change: {movement}"
                text += f"\n   Prev Close: ₹{p['prev_close']}"
                text += f"\n   Sector: {p['sector']}"
            else:
                text += f"\n⚠️ {p['symbol']} - {p['name']}"
                text += f"\n   Price unavailable: {p.get('error', 'Unknown error')}"

            text += "\n" + "-" * 30

        text += "\n" + "=" * 50 + "\n"
        text += "📊 Data from Yahoo Finance\n"
        text += "=" * 50 + "\n"

        return text

    def format_prices_for_prompt(self, prices: List[Dict]) -> str:
        """
        Format prices for GPT prompt (concise version)
        """
        if not prices:
            return "No price data available."

        text = "\nCurrent NSE Prices:\n"
        for p in prices:
            if p["current"] != "N/A":
                if p["change"] > 0:
                    arrow = "↑"
                elif p["change"] < 0:
                    arrow = "↓"
                else:
                    arrow = "→"
                text += (
                    f"- {p['symbol']}: ₹{p['current']} {arrow} {p['change_percent']}%\n"
                )
            else:
                text += f"- {p['symbol']}: Price unavailable\n"

        return text

    def analyze_for_newbie(
        self, news_text: str, watch_list: List[Dict], time_of_day: str
    ) -> str:
        """
        Send news and prices to GPT and get beginner-friendly analysis
        """

        # Fetch live prices
        print("📡 Fetching live NSE prices...")
        prices = self.fetch_nse_prices(watch_list)
        price_text = self.format_prices_for_prompt(prices)

        # Create watch list text
        watch_list_text = "\n".join(
            [
                f"- {stock['symbol']} ({stock['name']}) - Sector: {stock['sector']}"
                for stock in watch_list
            ]
        )

        # Build the prompt
        system_prompt = """You are a friendly market assistant for Indian stock market beginners. 
        Your goal is to explain news impact in simple terms WITHOUT giving financial advice.
        Focus on education: help beginners understand WHY news might affect certain sectors.
        Never say "buy" or "sell". Instead say "might be volatile" or "could see interest".
        Always remind that markets are unpredictable.
        Use the current stock prices to provide context in your analysis."""

        user_prompt = f"""Time: {time_of_day} (Indian market hours)

            Watch list Stocks:
            {watch_list_text}

            Current Prices:
            {price_text}

            News:
            {news_text}

            Please provide:
            1. SUMMARY: 2 lines on today's major theme
            2. PRICE MOVEMENTS: Briefly comment on how your watch list is moving today
            3. SECTOR IMPACT: How different sectors might be affected by news (explain why)
            4. WATCH LIST SPECIFIC: For each stock, what in today's news relates to it
            5. BEGINNER TIP: One thing a newbie should learn from today's market action

            Keep it simple, no jargon without explanation."""

        try:
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                max_tokens=800,
            )

            analysis = response.choices[0].message.content

            # Add price summary at the top for console output
            price_display = self.format_prices_for_display(prices)
            full_output = price_display + "\n\n" + "AI ANALYSIS:\n" + analysis

            return full_output

        except Exception as e:
            error_msg = f"Analysis failed: {e}."

            # Still show prices even if GPT fails
            price_display = self.format_prices_for_display(prices)
            return (
                price_display
                + "\n\n"
                + f"⚠️ {error_msg}\n\nHere's raw news instead:\n\n{news_text}"
            )

    def detect_theme(self, news_text: str) -> str:
        """
        Extract the main market theme from news
        """
        try:
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Extract the main market theme from today's news in 3-4 words. Examples: 'War impact on oil', 'IT earnings season', 'RBI policy effect', 'Global recession fears'",
                    },
                    {"role": "user", "content": news_text[:1000]},
                ],
                temperature=0.3,
                max_tokens=20,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Theme detection failed: {e}")
            return "Mixed market themes"
