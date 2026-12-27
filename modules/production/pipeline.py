import os
import asyncio
import edge_tts
from moviepy import TextClip, ColorClip, CompositeVideoClip, AudioFileClip, VideoFileClip
from modules.database import SessionLocal, ContentScript, VideoProduction
from modules.production.stock_fetcher import fetch_pixabay_video
from loguru import logger

TEMP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../temp")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../output")
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

async def generate_voiceover(text: str, output_audio_path: str):
    communicate = edge_tts.Communicate(text, "en-US-ChristopherNeural", rate="+10%")
    await communicate.save(output_audio_path)

def render_video(script_id: int = None):
    session = SessionLocal()
    if not script_id:
        script = session.query(ContentScript).order_by(ContentScript.id.desc()).first()
    else:
        script = session.query(ContentScript).filter_by(id=script_id).first()
        
    if not script:
        logger.error("No script found to render video.")
        return None
        
    logger.info(f"Producing video for script ID {script.id}: {script.title}")
    
    audio_filename = f"audio_{script.id}.mp3"
    audio_path = os.path.join(TEMP_DIR, audio_filename)
    
    # 1. Generate Voiceover using edge-tts
    asyncio.run(generate_voiceover(script.full_script, audio_path))
    
    # 2. Build Video via MoviePy
    audio_clip = AudioFileClip(audio_path)
    duration = audio_clip.duration + 0.5
    
    # Try fetching Pixabay stock video background
    stock_video_path = os.path.join(TEMP_DIR, "stock_bg.mp4")
    downloaded_stock = fetch_pixabay_video(query=script.title, output_path=stock_video_path)
    
    bg_clip = None
    if downloaded_stock and os.path.exists(downloaded_stock):
        try:
            bg_clip = VideoFileClip(downloaded_stock).without_audio()
            if bg_clip.duration < duration:
                loops = int(duration // bg_clip.duration) + 1
                from moviepy import concatenate_videoclips
                bg_clip = concatenate_videoclips([bg_clip] * loops)
            bg_clip = bg_clip.subclipped(0, duration)
            bg_clip = bg_clip.resized(height=1920)
            logger.info("Using Pixabay stock video background successfully.")
        except Exception as e:
            logger.warning(f"Failed to process stock video clip ({e}), falling back to cinematic color background.")
            bg_clip = None
            
    if not bg_clip:
        bg_clip = ColorClip(size=(1080, 1920), color=(15, 23, 42)).with_duration(duration)
    
    # Ensure background video has NO audio so it doesn't conflict with voiceover
    bg_clip = bg_clip.without_audio()
    
    # Create Title/Hook text overlay (MoviePy 2.x compatible)
    try:
        txt_clip = TextClip(
            text=script.hook, 
            font_size=65, 
            color='white', 
            size=(960, 1920), 
            method='caption', 
            text_align='center', 
            font='Arial'
        ).with_duration(duration).with_position(('center', 'center'))
        
        video = CompositeVideoClip([bg_clip, txt_clip])
    except Exception as e:
        logger.warning(f"TextClip failed ({e}), rendering background video without text.")
        video = bg_clip
        
    # Explicitly bind the voiceover audio to the final composite video clip
    video = video.with_audio(audio_clip)
    
    output_filename = f"short_{script.id}.mp4"
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    
    logger.info(f"Rendering video to {output_path} (Duration: {duration:.1f}s)...")
    video.write_videofile(
        output_path, 
        fps=24, 
        codec='libx264', 
        audio_codec='aac', 
        preset='ultrafast',
        logger=None
    )
    
    audio_clip.close()
    video.close()
    
    prod_obj = VideoProduction(
        script_id=script.id,
        video_path=output_path,
        audio_path=audio_path,
        duration=duration,
        status="rendered"
    )
    session.add(prod_obj)
    script.status = "produced"
    session.commit()
    session.close()
    
    logger.info(f"Successfully generated video at: {output_path}")
    return output_path

if __name__ == "__main__":
    render_video()
