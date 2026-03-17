import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Dict
import time


class NewsFetcher:
    def __init__(self, keywords: List[str]):
        self.keywords = keywords
        self.base_url = "https://news.google.com/rss/search"

    """
    Fetch news from Google News RSS for each keyword
    """

    def fetch_news(self, max_articles_per_keyword: int = 3) -> List[Dict[str, str]]:
        all_articles = []
        for keyword in self.keywords:
            try:
                params = {
                    "q": keyword,
                    "hl": "en-IN",  # English, India region
                    "gl": "IN",  # Geo location India
                    "ceid": "IN:en",  # India edition
                }

                # Make the request to Google News RSS
                response = requests.get(self.base_url, params=params, timeout=10)

                if response.status_code == 200:
                    # Parse the XML response
                    root = ET.fromstring(response.content)
                    items = root.findall(".//item")
                    # Extract articles
                    articles = []

                    for item in items[
                        :max_articles_per_keyword
                    ]:  # Limit articles per keyword
                        title = (
                            item.find("title").text
                            if item.find("title") is not None
                            else "No Title"
                        )
                        link = (
                            item.find("link").text
                            if item.find("link") is not None
                            else "No Link"
                        )
                        pub_date = (
                            item.find("pubDate").text
                            if item.find("pubDate") is not None
                            else "No Date"
                        )

                        articles.append(
                            {
                                "keyword": keyword,
                                "title": title,
                                "link": link,
                                "pub_date": pub_date,
                            }
                        )
                        all_articles.extend(articles)

                time.sleep(1)  # Sleep to avoid hitting rate limits

            except Exception as e:
                print(f"Error fetching news for keyword '{keyword}': {e}")

            seen_titles = set()
            unique_articles = []

            # Remove duplicates based on title (simple dedup)
            for article in all_articles:
                if article["title"] not in seen_titles:
                    seen_titles.add(article["title"])
                    unique_articles.append(article)

            return unique_articles

    def format_news_for_articles(self, articles: List[Dict[str, str]]) -> str:
        if not articles:
            return "No relevant news articles found."
        formatted = "Here are the latest news articles relevant to your watch list:\n\n"

        for i, article in enumerate(articles, 1):
            formatted += f"{i}. {article['title']}\n"
            formatted += f"Source: {article['keyword']}\n\n"
            formatted += f"Published on: {article['pub_date']}\n"
            formatted += f"Link: {article['link']}\n\n"
            formatted += f"Time: {article['pub_date'][:16]}\n\n"
        return formatted


if __name__ == "__main__":
    from config import NEWS_KEYWORDS

    news_fetcher = NewsFetcher(NEWS_KEYWORDS)
    articles = news_fetcher.fetch_news()
    formatted_news = news_fetcher.format_news_for_articles(articles)
    print(formatted_news)
