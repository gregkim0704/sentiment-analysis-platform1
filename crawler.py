import requests
from bs4 import BeautifulSoup
from datetime import datetime
import logging
from typing import List, Optional

from models.db_models import Article, Company
from database import db_session
from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Example: Configurable sources (could be extended to load from DB or config file)
DEFAULT_SOURCES = [
    # Add more sources as needed
    "https://news.ycombinator.com/",  # Example placeholder
]

class Crawler:
    def __init__(self, sources: Optional[List[str]] = None):
        self.sources = sources or getattr(config, 'CRAWLER_SOURCES', DEFAULT_SOURCES)

    def fetch_articles(self):
        """Fetch articles from all configured sources."""
        for source_url in self.sources:
            logger.info(f"Crawling source: {source_url}")
            try:
                articles = self._crawl_source(source_url)
                self._store_articles(articles, source_url)
            except Exception as e:
                logger.error(f"Error crawling {source_url}: {e}")

    def _crawl_source(self, url: str) -> List[dict]:
        """Crawl a single source and extract articles. Returns list of dicts."""
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')
        articles = []
        # Example: extract articles (customize per source)
        for item in soup.find_all('a'):
            title = item.get_text(strip=True)
            link = item.get('href')
            if not title or not link:
                continue
            articles.append({
                'title': title,
                'content': '',  # Content extraction logic can be added
                'url': link,
                'published_at': datetime.utcnow(),  # Placeholder
                'source': url
            })
        return articles

    def _store_articles(self, articles: List[dict], source_url: str):
        """Store crawled articles in the database, avoiding duplicates by URL."""
        with db_session() as db:
            for art in articles:
                # Check for duplicate by URL
                exists = db.query(Article).filter_by(url=art['url']).first()
                if exists:
                    continue
                # Optionally, map to company by keyword in title/content
                company_id = None
                if hasattr(Company, 'name'):
                    company = db.query(Company).filter(Company.name.in_([art['title']])).first()
                    if company:
                        company_id = company.id
                article = Article(
                    title=art['title'],
                    content=art['content'],
                    source=art['source'],
                    url=art['url'],
                    published_at=art['published_at'],
                    company_id=company_id,
                    author_id=None  # Could be set if author extraction is implemented
                )
                db.add(article)
            db.commit()

if __name__ == "__main__":
    crawler = Crawler()
    crawler.fetch_articles()
