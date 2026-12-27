import feedparser
from modules.database import SessionLocal, TrendItem
from loguru import logger
import random

def scan_reddit():
    logger.info("Scanning Tech & AI news feeds / Reddit...")
    trends = []
    
    # 1. RSS Feeds (Reliable, never get 403 blocked unlike Reddit JSON API)
    rss_urls = [
        "https://news.google.com/rss/search?q=Artificial+Intelligence+technology+breakthrough&hl=en-US&gl=US&ceid=US:en",
        "https://feeds.feedburner.com/TechCrunch/",
        "https://www.theverge.com/rss/index.xml"
    ]
    
    for url in rss_urls:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:10]:
                title = entry.get("title")
                link = entry.get("link")
                if title:
                    trends.append({
                        "title": title,
                        "source": "rss_feed",
                        "url": link,
                        "score": float(random.randint(500, 1500))
                    })
        except Exception as e:
            logger.error(f"Error parsing RSS {url}: {e}")
            
    # 2. Curated viral hooks pool if feeds are empty
    if not trends:
        trends = [
            {"title": "OpenAI Just Dropped a Secret Update That Changes Everything", "source": "curated", "url": "", "score": 999.0},
            {"title": "Why Autonomous AI Agents Will Replace Standard Software", "source": "curated", "url": "", "score": 888.0},
            {"title": "The Dark Reality of How AI Algorithms Control Your Attention", "source": "curated", "url": "", "score": 777.0},
            {"title": "Quantum Computing Breakthrough Solves Decades-Old Cryptography Problem", "source": "curated", "url": "", "score": 666.0},
            {"title": "Robotics Lab Unveils Humanoid Robot With Real-Time Reasoning", "source": "curated", "url": "", "score": 555.0}
        ]
        
    session = SessionLocal()
    for t in trends:
        item = TrendItem(title=t["title"], source=t["source"], url=t["url"], score=t["score"])
        session.add(item)
    session.commit()
    
    # Pick a random trend from all collected items to ensure absolute variety on every run
    all_trends = session.query(TrendItem).all()
    selected_trend = random.choice(all_trends) if all_trends else None
    chosen_title = selected_trend.title if selected_trend else "The Future of Autonomous AI Agents"
    
    session.close()
    
    logger.info(f"Scanned {len(trends)} items. Selected random trending topic: '{chosen_title}'")
    return chosen_title

if __name__ == "__main__":
    scan_reddit()
