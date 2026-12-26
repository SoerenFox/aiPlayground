import requests
from modules.database import SessionLocal, TrendItem
from loguru import logger
import random

def scan_reddit():
    logger.info("Scanning Reddit for viral Tech & AI trends...")
    trends = []
    subreddits = ["technology", "ArtificialIntelli", "Futurology", "MachineLearning", "OpenAI"]
    
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    for sub in subreddits:
        url = f"https://www.reddit.com/r/{sub}/hot.json?limit=15"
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
                    if title and not post.get("stickied", False):
                        full_url = f"https://reddit.com{permalink}"
                        trends.append({
                            "title": title,
                            "source": f"reddit/r/{sub}",
                            "url": full_url,
                            "score": float(score)
                        })
        except Exception as e:
            logger.error(f"Error scanning r/{sub}: {e})")
            
    # Fallback default pool if offline or rate-limited
    if not trends:
        trends = [
            {"title": "AI Is Changing Coding Faster Than Anyone Expected", "source": "fallback", "url": "", "score": 999.0},
            {"title": "The Hidden Psychology Behind Why Short-Form Videos Are Addictive", "source": "fallback", "url": "", "score": 888.0},
            {"title": "Robotics Breakthroughs Are Unlocking Human-Like Dexterity", "source": "fallback", "url": "", "score": 777.0},
            {"title": "Quantum Computing Reaches New Milestone in Error Correction", "source": "fallback", "url": "", "score": 666.0}
        ]
        
    session = SessionLocal()
    for t in trends:
        item = TrendItem(title=t["title"], source=t["source"], url=t["url"], score=t["score"])
        session.add(item)
    session.commit()
    
    # Pick a random trend from top scored items to ensure variety on each run
    top_trends = session.query(TrendItem).order_by(TrendItem.score.desc()).limit(15).all()
    selected_trend = random.choice(top_trends) if top_trends else None
    chosen_title = selected_trend.title if selected_trend else "The Future of Autonomous AI Agents"
    
    session.close()
    
    logger.info(f"Scanned {len(trends)} trends. Selected random trending topic: '{chosen_title}'")
    return chosen_title

if __name__ == "__main__":
    scan_reddit()
