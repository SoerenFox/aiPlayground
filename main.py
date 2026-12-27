from modules.database import init_db
from modules.research.scanner import scan_reddit
from modules.content.generator import generate_script
from modules.production.pipeline_v2 import render_video_v2
from loguru import logger
import sys

def main():
    logger.info("=== STARTING AI FACELESS CHANNEL PIPELINE (V2 MULTI-LAYER) ===")
    
    # 0. Initialize Database
    init_db()
    
    # 1. Run Trend Scanner (Module 1) - Scans clean non-AI tech / physics / quantum topics
    top_topic = scan_reddit()
    
    # 2. Run Script Generator (Module 2) - Generates oversized 60s+ information-dense script
    script_data = generate_script(top_topic)
    
    # 3. Run V2 Multi-Layer Video Production Pipeline (Module 3)
    # Generates: Vertical 9:16 format, dynamic PowerPoint background slides, talking avatar sprite, and live subtitles
    video_path = render_video_v2(script_data["id"])
    
    logger.info("=== V2 PIPELINE EXECUTION COMPLETED SUCCESSFULLY ===")
    logger.info(f"Generated V2 Multi-Layer Video Output: {video_path}")

if __name__ == "__main__":
    main()


