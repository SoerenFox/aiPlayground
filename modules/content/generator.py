import os
import google.generativeai as genai
from dotenv import load_dotenv
from modules.database import SessionLocal, ContentScript, TrendItem
from loguru import logger

load_dotenv()
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_KEY and GEMINI_KEY != "your_gemini_api_key_here":
    genai.configure(api_key=GEMINI_KEY)

def generate_script(topic_title: str = None):
    session = SessionLocal()
    if not topic_title:
        trend = session.query(TrendItem).order_by(TrendItem.id.desc()).first()
        topic_title = trend.title if trend else "Why Artificial Intelligence is Rewriting the Rules of Human Creativity"
    
    logger.info(f"Generating 30-60s YouTube Short script for: '{topic_title}'")
    
    prompt = f"""
    You are an expert viral short-form video creator (YouTube Shorts, TikTok, Reels).
    Write a high-retention 40-second script about: "{topic_title}".
    
    Structure your response strictly with these headers:
    HOOK: (A powerful 3-second attention grabber, max 15 words)
    BODY: (The core value, fast-paced insight, 3 short engaging sentences)
    CTA: (Call to action to subscribe/follow for more daily AI insights)
    TAGS: (Comma separated hashtags #shorts #ai #technology)
    """
    
    hook, body, cta, tags = "", "", "", "#shorts #ai #technology"
    
    if GEMINI_KEY and GEMINI_KEY != "your_gemini_api_key_here":
        try:
            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content(prompt)
            text = response.text
            
            lines = text.split("\n")
            current_section = None
            for line in lines:
                if "HOOK:" in line:
                    hook = line.replace("HOOK:", "").strip()
                elif "BODY:" in line:
                    body = line.replace("BODY:", "").strip()
                elif "CTA:" in line:
                    cta = line.replace("CTA:", "").strip()
                elif "TAGS:" in line:
                    tags = line.replace("TAGS:", "").strip()
        except Exception as e:
            logger.warning(f"Gemini API failed: {e}. Using intelligent offline fallback generator.")
            
    if not hook or not body:
        # Intelligent fallback template
        hook = f"Wait! This new breakthrough about {topic_title[:30]} changes everything!"
        body = "Most people have no idea how fast this is evolving. Experts are calling it the biggest technological shift of our decade. If you ignore this now, you will fall behind."
        cta = "Subscribe right now for daily cutting-edge AI breakthroughs!"
        tags = "#shorts #ai #tech #future"
        
    full_script = f"{hook} {body} {cta}"
    
    script_obj = ContentScript(
        title=topic_title,
        hook=hook,
        body=body,
        cta=cta,
        full_script=full_script,
        tags=tags,
        status="draft"
    )
    session.add(script_obj)
    session.commit()
    script_id = script_obj.id
    session.close()
    
    logger.info(f"Generated script ID {script_id} successfully.")
    return {
        "id": script_id,
        "title": topic_title,
        "hook": hook,
        "body": body,
        "cta": cta,
        "full_script": full_script,
        "tags": tags
    }

if __name__ == "__main__":
    generate_script()
