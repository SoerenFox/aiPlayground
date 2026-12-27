import os
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip, CompositeVideoClip
from loguru import logger

TEMP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../temp")
os.makedirs(TEMP_DIR, exist_ok=True)

def generate_slide_images(script_sections: list, width: int = 1080, height: int = 1920) -> list:
    """
    Generates professional vertical 9:16 PowerPoint-style slides for each script section.
    Returns a list of image file paths with their assigned durations.
    """
    slide_files = []
    
    # Professional dark tech color palette (Slate / Navy / Cyan accents)
    bg_colors = [
        (15, 23, 42),    # Deep Slate
        (30, 27, 75),    # Deep Indigo
        (17, 24, 39),    # Dark Charcoal
        (22, 78, 99)     # Deep Teal
    ]
    
    # Try loading a clean system font, fallback to default if unavailable
    try:
        title_font = ImageFont.truetype("arial.ttf", 60)
        body_font = ImageFont.truetype("arial.ttf", 45)
    except Exception:
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()

    for idx, section in enumerate(script_sections):
        img = Image.new("RGB", (width, height), color=random_color := bg_colors[idx % len(bg_colors)])
        draw = ImageDraw.Draw(img)
        
        # Draw subtle header banner or branding
        draw.rectangle([(80, 150), (1000, 175)], fill=(56, 189, 248)) # Cyan accent bar
        
        # Title / Section Header
        title_text = f"KEY INSIGHT #{idx + 1}"
        draw.text((80, 220), title_text, fill=(56, 189, 248), font=title_font)
        
        # Word wrap body text onto slide
        margin = 80
        max_width = width - (margin * 2)
        words = section.split(" ")
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            # Approximate width check
            if len(test_line) * 25 < max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
            
        # Draw body text lines centered vertically
        y_text = 400
        for line in lines[:12]: # Max 12 lines per slide
            draw.text((margin, y_text), line, fill=(241, 245, 249), font=body_font)
            y_text += 70
            
        # Save slide image
        slide_path = os.path.join(TEMP_DIR, f"slide_{idx}.png")
        img.save(slide_path)
        slide_files.append(slide_path)
        
    logger.info(f"Generated {len(slide_files)} dynamic background slides.")
    return slide_files
