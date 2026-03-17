from config import WATCH_LIST, NEWS_KEYWORDS, GPT_MODEL, OPENAI_API_KEY, SCHEDULE_TIMES
from news_fetcher import NewsFetcher
from analyzer import MarketAnalyzer
from reporter import Reporter
from scheduler import Scheduler
from datetime import datetime
import sys


class MarketPulse:
    def __init__(self):
        print("🚀 Initializing Market Pulse Agent...")

        # Initialize components
        self.news_fetcher = NewsFetcher(NEWS_KEYWORDS)
        self.analyzer = MarketAnalyzer(OPENAI_API_KEY, GPT_MODEL)
        self.reporter = Reporter(WATCH_LIST)
        self.scheduler = Scheduler()

        # Track daily theme (changes as world changes)
        self.current_theme = ""

        print("✅ Market Pulse Ready!")

    """
    Run a complete market session
    """

    def run_session(self, session_name: str):
        print(f"\n📡 Running {session_name} analysis...")

        # Step 1: Fetch news
        news_articles = self.news_fetcher.fetch_news()
        news_text = self.news_fetcher.format_news_for_articles(news_articles)

        # Step 2: Detect theme (once per day)
        if session_name == "Pre-market" or not self.current_theme:
            self.current_theme = self.analyzer.detect_theme(news_text)

        # Step 3: Get GPT analysis
        analysis = self.analyzer.analyze_for_newbie(news_text, WATCH_LIST, session_name)

        # Step 4: Generate report
        self.reporter.console_report(
            session_name, len(news_articles), analysis, self.current_theme
        )

        # Step 5: Save report to file
        self.reporter.save_history(session_name, analysis, self.current_theme)
        print(f"\n✅ {session_name} complete. Data saved.")

    """ 
    Start the agent with scheduled sessions 
    """

    def start(self):
        # Map time sessions
        session_names = ["Pre-market", "Post-open", "Pre-close", "Post-close"]

        # Schedule all sessions
        for time_str, session_name in zip(SCHEDULE_TIMES, session_names):
            self.scheduler.add_job(time_str, self.run_session, session_name)

        # For immediate testing (remove in production)
        if len(sys.argv) > 1 and sys.argv[1] == "--test":
            print("\n🧪 Test Mode: Running all sessions now...")
            for session in session_names:
                self.run_session(session)
                input("\nPress Enter for next session...")
        else:
            # Run scheduler
            self.scheduler.run()


if __name__ == "__main__":
    agent = MarketPulse()
    agent.start()
