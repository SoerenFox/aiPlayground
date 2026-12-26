import os
import google.generativeai as genai
from dotenv import load_dotenv
from modules.database import SessionLocal, ContentScript, TrendItem
from loguru import logger
import random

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
            model = genai.GenerativeModel("gemini-2.5-flash")
            response = model.generate_content(prompt)
            text = response.text
            
            lines = text.split("\n")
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
            logger.warning(f"Gemini API failed: {e}. Using dynamic AI fallback generator.")
            
    if not hook or not body:
        hooks = [
            f"Stop scrolling! {topic_title} is moving faster than anyone realizes.",
            f"This changes everything about {topic_title[:30]}...",
            f"Most people are completely ignoring this massive shift in {topic_title[:25]}.",
            f"You won't believe what just happened regarding {topic_title[:30]}!"
        ]
        bodies = [
            "Industry leaders are scrambling behind closed doors. New capabilities are being unlocked every single day. If you aren't paying attention right now, you risk getting left behind.",
            "The numbers speak for themselves. Efficiency is skyrocketing while costs plummet. Experts predict this will redefine our daily workflows before the year ends.",
            "What used to take months now happens in seconds. The barrier to entry has completely vanished. Those who adapt early will capture all the upside."
        ]
        ctas = [
            "Hit subscribe right now so you never miss out on the future!",
            "Drop a comment and follow for your daily tech breakthrough!",
            "Save this video and follow for more cutting-edge AI updates!"
        ]
        hook = random.choice(hooks)
        body = random.choice(bodies)
        cta = random.choice(ctas)
        tags = "#shorts #ai #tech #future #innovation"
        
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
