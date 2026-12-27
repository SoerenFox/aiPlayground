import feedparser
from modules.database import SessionLocal, TrendItem
from loguru import logger
import random

def scan_reddit():
    logger.info("Scanning non-AI Tech, Physics, Quantum, and Robotics news feeds...")
    trends = []
    
    # Non-AI tech, science, physics, robotics, and hardware feeds (strictly NO AI)
    rss_urls = [
        "https://feeds.feedburner.com/TechCrunch/",
        "https://www.theverge.com/rss/index.xml",
        "https://rss.sciencedaily.com/top_news/top_science.xml",
        "https://gizmodo.com/rss"
    ]
    
    # Keywords to strictly filter out any AI / Artificial Intelligence topics
    forbidden_keywords = ["ai", "artificial intelligence", "chatgpt", "openai", "llm", "machine learning", "neural network", "deep learning", "algorithm", "anthropic", "gemini", "bard"]
    
    for url in rss_urls:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:15]:
                title = entry.get("title")
                link = entry.get("link")
                if title:
                    lower_title = title.lower()
                    if not any(fk in lower_title for fk in forbidden_keywords):
                        trends.append({
                            "title": title,
                            "source": "rss_feed_clean",
                            "url": link,
                            "score": float(random.randint(500, 1500))
                        })
        except Exception as e:
            logger.error(f"Error parsing RSS {url}: {e}")
            
    # Curated non-AI physics, space, hardware, and engineering viral hooks pool
    if not trends:
        trends = [
            {"title": "Quantum Error Correction Just Crossed the Physical Scaling Threshold", "source": "curated", "url": "", "score": 999.0},
            {"title": "Next-Gen Solid-State Batteries Achieve 1,000 Mile Range in Electric Vehicles", "source": "curated", "url": "", "score": 888.0},
            {"title": "Room-Temperature Superconductors: The New Physics Breakthrough", "source": "curated", "url": "", "score": 777.0},
            {"title": "NASA Unveils Nuclear Thermal Rocket Design for Manned Mars Missions", "source": "curated", "url": "", "score": 666.0},
            {"title": "Graphene Microchips Operate at Terahertz Frequencies Without Overheating", "source": "curated", "url": "", "score": 555.0}
        ]
        
    session = SessionLocal()
    for t in trends:
        item = TrendItem(title=t["title"], source=t["source"], url=t["url"], score=t["score"])
        session.add(item)
    session.commit()
    
    all_trends = session.query(TrendItem).all()
    clean_trends = [t for t in all_trends if not any(fk in t.title.lower() for fk in forbidden_keywords)]
    
    selected_trend = random.choice(clean_trends) if clean_trends else None
    chosen_title = selected_trend.title if selected_trend else "Next-Gen Solid-State Batteries Achieve 1,000 Mile Range"
    
    session.close()
    
    logger.info(f"Scanned clean items. Selected random non-AI topic: '{chosen_title}'")
    return chosen_title

if __name__ == "__main__":
    scan_reddit()
