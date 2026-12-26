from modules.database import init_db
from modules.research.scanner import scan_reddit
from modules.content.generator import generate_script
from modules.production.pipeline import render_video
from loguru import logger
import sys

def main():
    logger.info("=== STARTING AI FACELESS CHANNEL PIPELINE (MVP) ===")
    
    # 0. Initialize Database
    init_db()
    
    # 1. Run Trend Scanner (Module 1)
    trends = scan_reddit()
    top_topic = trends[0]["title"] if trends else "The Future of Autonomous AI Agents"
    
    # 2. Run Script Generator (Module 2)
    script_data = generate_script(top_topic)
    
    # 3. Run Video Production Pipeline (Module 3)
    video_path = render_video(script_data["id"])
    
    logger.info("=== MVP EXECUTION COMPLETED SUCCESSFULLY ===")
    logger.info(f"Generated Video Output: {video_path}")

if __name__ == "__main__":
    main()
