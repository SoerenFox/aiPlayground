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
        trend = session.query(TrendItem.title).all()
        topic_title = random.choice(trend)[0] if trend else "Why Artificial Intelligence is Rewriting the Rules of Human Creativity"
    
    logger.info(f"Generating 45-60s YouTube Short script for: '{topic_title}'")
    
    prompt = f"""
    You are an expert viral short-form video creator (YouTube Shorts, TikTok, Reels).
    Write a high-retention 50 to 60-second script about: "{topic_title}".
    Make it detailed, engaging, fast-paced, and comprehensive so it takes at least 50 seconds to read aloud (around 130-150 words).
    
    Structure your response strictly with these headers:
    HOOK: (A powerful 3-second attention grabber, max 15 words)
    BODY: (Detailed body paragraphs, explaining the core value and insights in depth across 5-6 engaging sentences)
    CTA: (Call to action to subscribe/follow for more daily AI insights)
    TAGS: (Comma separated hashtags #shorts #ai #technology)
    """
    
    hook, body, cta, tags = "", "", "", "#shorts #ai #technology"
    
    if GEMINI_KEY and GEMINI_KEY != "your_gemini_api_key_here":
        try:
            model = genai.GenerativeModel("gemini-3.5-flash")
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
            f"Stop scrolling! Everything you thought you knew about {topic_title} is completely wrong.",
            f"This brand new breakthrough in {topic_title[:30]} changes the entire industry overnight.",
            f"Most people are blind to how fast {topic_title[:25]} is evolving right now.",
            f"You will not believe what researchers just uncovered regarding {topic_title[:30]}!"
        ]
        bodies = [
            f"For years, experts claimed this level of advancement was decades away. But new milestones in {topic_title[:25]} have shattered every single timeline. Companies and laboratories are racing to deploy these systems before competitors gain the upper hand. The efficiency gains alone are mind-blowing, reducing hours of work into mere seconds while unlocking entirely new creative and technical possibilities.",
            f"Behind closed doors, industry giants are completely restructuring their roadmaps around this revelation. What makes this particular breakthrough so revolutionary is its adaptability and raw speed. Analysts are already predicting a massive shift in market dominance over the next twelve months. If you fail to understand how this impacts your workflow today, catching up tomorrow will be nearly impossible.",
            f"The implications go far beyond what meets the eye. Early testers report unprecedented performance leaps that defy conventional computing limits. As open-source communities and enterprise labs alike adopt these frameworks, we are witnessing the birth of a brand new technological era. Staying ahead of this curve is no longer optional—it is the ultimate competitive advantage."
        ]
        ctas = [
            "Hit subscribe right now so you never miss out on tomorrow's breakthrough!",
            "Drop your thoughts in the comments and follow for your daily tech edge!",
            "Save this video and follow right now to stay ahead of the AI wave!"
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
    
    logger.info(f"Generated script ID {script_id} successfully (Length: {len(full_script)} chars).")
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
