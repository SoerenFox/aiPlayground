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
    
    logger.info(f"Generating 80-100s extended non-AI tech script for: '{topic_title}'")
    
    prompt = f"""
    You are an expert investigative tech journalist. Write an oversized, dense, fact-packed script about: "{topic_title}".
    STRICT RULE: Absolutely NO mention of Artificial Intelligence, AI, ChatGPT, OpenAI, or LLMs. Focus on hardware, physics, quantum, aerospace, robotics.
    Target word count: 320 to 380 words (75 to 90 seconds continuous voiceover).
    
    Structure your response strictly with these headers:
    HOOK: (Punchy attention grabber, max 15 words)
    BODY: (Deep informational breakdown with 7 concrete technical facts across 12-14 dense sentences)
    CTA: (Engaging call to action)
    TAGS: (Comma separated hashtags #shorts #technology #physics #engineering)
    """
    
    hook, body, cta, tags = "", "", "", "#shorts #technology #physics"
    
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
            logger.warning(f"Gemini API failed: {e}. Using 60s+ non-AI fallback generator.")
            
    if not hook or not body or len(body.split()) < 180:
        fallbacks = [
            {
                "hook": f"Stop scrolling! This solid-state battery breakthrough just eliminated electric vehicle range anxiety forever.",
                "body": f"For over a decade, lithium-ion limitations kept electric vehicles capped around three hundred miles per charge. But new laboratory breakthroughs utilizing a pure lithium anode and sulfide-based solid electrolytes have shattered previous energy density ceilings. This new cell chemistry achieves an astounding five hundred watt-hours per kilogram, nearly doubling standard commercial capacity. Furthermore, internal resistance drops by sixty percent, allowing a zero to eighty percent recharge in just under seven minutes without thermal runaway risks. Commercial manufacturing plants are already retooling production lines, with first-generation commercial vehicles hitting highways by late twenty twenty-seven. Drivers will finally experience true one-thousand-mile range on a single charge while battery lifespan extends past twenty years of daily commuting cycles. Engineers solved the dendrite penetration problem by introducing a microscopic ceramic interlayer that blocks lithium filament growth during high-voltage cycling. This milestone completely transforms heavy freight trucking and commercial aviation electrification timelines, making fossil fuel phase-out an achievable engineering reality within this decade. Additional thermal management improvements utilizing composite carbon cooling fins ensure operating temperatures remain stable even under continuous high-drain acceleration cycles.",
                "cta": "Hit subscribe right now so you never miss out on major engineering breakthroughs!"
            },
            {
                "hook": f"Quantum error correction just crossed the physical threshold required for fault-tolerant scaling.",
                "body": f"Researchers recently demonstrated forty-eight logical qubits operating simultaneously with a logical error rate lower than any physical component. By utilizing Majorana zero modes embedded in topological superconductor nanowires, the system actively suppresses phase-flip and bit-flip noise without exponentially increasing overhead. This eliminates the need for millions of noisy physical qubits previously thought mandatory for practical quantum supremacy. Commercial deployment schedules have consequently accelerated by nearly four years, targeting secure global financial transactions and molecular drug simulation by 2028. Energy consumption for cooling infrastructure drops from megawatts down to kilowatt scales thanks to novel dilution refrigerator designs. This is not theoretical physics anymore; it is active industrial engineering rewriting the laws of computation. Telecommunication networks are already testing quantum key distribution protocols to safeguard government infrastructure against future decryption threats posed by topological architectures. Furthermore, calibration time between operational cycles has been reduced from hours down to milliseconds using autonomous microwave tuning algorithms.",
                "cta": "Drop a comment and follow to stay ahead of deep science breakthroughs!"
            }
        ]
        chosen = random.choice(fallbacks)
        hook = chosen["hook"]
        body = chosen["body"]
        cta = chosen["cta"]
        tags = "#shorts #physics #quantum #engineering #science"
        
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
    
    logger.info(f"Generated 60s+ non-AI script ID {script_id} successfully (Length: {len(full_script)} chars).")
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
