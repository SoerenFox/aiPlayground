import requests
from modules.database import SessionLocal, TrendItem
from loguru import logger

def scan_reddit():
    logger.info("Scanning Reddit for viral Tech & AI trends...")
    trends = []
    subreddits = ["technology", "ArtificialIntelli", "Futurology"]
    
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    for sub in subreddits:
        url = f"https://www.reddit.com/r/{sub}/hot.json?limit=5"
        try:
            resp = requests.get(url, headers=headers, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                children = data.get("data", {}).get("children", [])
                for child in children:
                    post = child.get("data", {})
                    title = post.get("title")
                    permalink = post.get("permalink")
                    score = post.get("score", 0)
                    if title:
                        full_url = f"https://reddit.com{permalink}"
                        trends.append({
                            "title": title,
                            "source": f"reddit/r/{sub}",
                            "url": full_url,
                            "score": float(score)
                        })
        except Exception as e:
            logger.error(f"Error scanning r/{sub}: {e}")
            
    # Fallback default trends if offline or rate-limited
    if not trends:
        trends = [
            {"title": "AI Is Changing Coding Faster Than Anyone Expected", "source": "fallback", "url": "", "score": 999.0},
            {"title": "The Hidden Psychology Behind Why Short-Form Videos Are Addictive", "source": "fallback", "url": "", "score": 888.0}
        ]
        
    session = SessionLocal()
    for t in trends:
        item = TrendItem(title=t["title"], source=t["source"], url=t["url"], score=t["score"])
        session.add(item)
    session.commit()
    session.session.close() if hasattr(session, 'session') else session.close()
    
    logger.info(f"Saved {len(trends)} trends to database.")
    return trends

if __name__ == "__main__":
    scan_reddit()
