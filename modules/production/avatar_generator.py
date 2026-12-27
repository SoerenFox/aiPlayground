import os
from PIL import Image, ImageDraw
from moviepy import ImageClip, CompositeVideoClip
from loguru import logger

TEMP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../temp")
os.makedirs(TEMP_DIR, exist_ok=True)

def generate_avatar_sprite() -> str:
    """
    Generates a minimalist talking avatar sprite (a friendly robot head/circle with a mouth indicator)
    to place in the foreground.
    """
    avatar_path = os.path.join(TEMP_DIR, "avatar_sprite.png")
    
    # Create 300x300 transparent circle avatar
    size = (300, 300)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Outer glow / border
    draw.ellipse([10, 10, 290, 290], fill=(15, 23, 42, 230), outline=(56, 189, 248, 255), width=6)
    
    # Eyes (Cyberpunk cyan dots)
    draw.ellipse([80, 100, 120, 140], fill=(56, 189, 248, 255))
    draw.ellipse([180, 100, 220, 140], fill=(56, 189, 248, 255))
    
    # Mouth (Speaking indicator bar)
    draw.rounded_rectangle([110, 190, 190, 215], radius=8, fill=(244, 63, 94, 255))
    
    img.save(avatar_path)
    logger.info(f"Generated talking avatar sprite at {avatar_path}")
    return avatar_path
