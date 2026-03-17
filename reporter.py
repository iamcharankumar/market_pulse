from datetime import datetime
from typing import List, Dict


class Reporter:
    def __init__(self, watch_list: List[Dict]):
        self.watch_list = watch_list
        self.history_file = "market_pulse_history.txt"

    """
    Print a beautiful console report
    """

    def console_report(
        self, time_of_day: str, news_count: int, analysis: str, theme: str = ""
    ):
        # Clear screen for fresh look
        print("\033c", end="")

        # Header
        print("=" * 60)
        print("📈 MARKET PULSE - NSE")
        print("=" * 60)
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %I:%M %p')}")
        print(f"Session: {time_of_day}")

        if theme:
            print(f"Today's Theme: {theme}")
        print(f"News Analyzed: {news_count} articles.")
        print("-" * 60)

        # Watch list reminder
        print("\n Your Watch List:")
        for stock in self.watch_list:
            print(f" - {stock['symbol']} ({stock['name']})")

        # Analysis
        print("\n📊 Market Analysis:")
        print(analysis)

        # Footer
        print("\n" + "=" * 60)
        print("⚠️  Remember: This is for education only")
        print("📱 Mobile version coming soon")
        print("=" * 60)

    """
    Save report to file for future learning
    """

    def save_history(
        self, time_of_day: str, news_count: int, analysis: str, theme: str = ""
    ):
        with open(self.history_file, "a") as f:
            f.write(f"Time: {datetime.now().strftime('%Y-%m-%d %I:%M %p')}\n")
            f.write(f"Session: {time_of_day}\n")
            if theme:
                f.write(f"Today's Theme: {theme}\n")
            f.write(f"News Analyzed: {news_count} articles.\n")
            f.write("Market Analysis:\n")
            f.write(analysis + "\n")
            f.write("=" * 60 + "\n\n")
