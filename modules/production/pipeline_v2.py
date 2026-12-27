import os
import asyncio
import edge_tts
from moviepy import TextClip, ColorClip, CompositeVideoClip, AudioFileClip, ImageClip, concatenate_videoclips
from modules.database import SessionLocal, ContentScript, VideoProduction
from modules.production.slide_generator import generate_slide_images
from modules.production.avatar_generator import generate_avatar_sprite
from loguru import logger

TEMP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../temp")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../output")
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

async def generate_voiceover(text: str, output_audio_path: str):
    communicate = edge_tts.Communicate(text, "en-US-ChristopherNeural", rate="+10%")
    await communicate.save(output_audio_path)

def render_video_v2(script_id: int = None):
    session = SessionLocal()
    if not script_id:
        script = session.query(ContentScript).order_by(ContentScript.id.desc()).first()
    else:
        script = session.query(ContentScript).filter_by(id=script_id).first()
        
    if not script:
        logger.error("No script found to render video V2.")
        return None
        
    logger.info(f"Producing V2 Multi-Layer video for script ID {script.id}: {script.title}")
    
    audio_filename = f"audio_{script.id}.mp3"
    audio_path = os.path.join(TEMP_DIR, audio_filename)
    
    # 1. Generate Voiceover
    asyncio.run(generate_voiceover(script.full_script, audio_path))
    
    audio_clip = AudioFileClip(audio_path)
    total_duration = audio_clip.duration + 0.5
    
    # 2. Split body into semantic chunks for dynamic PowerPoint slides
    body_text = script.body
    sentences = [s.strip() for s in body_text.replace("!", ".").replace("?", ".").split(".") if s.strip()]
    
    # Group sentences into 3-4 slides
    chunk_size = max(1, len(sentences) // 3)
    slide_chunks = []
    for i in range(0, len(sentences), chunk_size):
        chunk = ". ".join(sentences[i:i+chunk_size]) + "."
        if chunk.strip(". "):
            slide_chunks.append(chunk)
            
    if not slide_chunks:
        slide_chunks = [script.body]
        
    # Generate slide image files
    slide_paths = generate_slide_images(slide_chunks)
    duration_per_slide = total_duration / len(slide_paths)
    
    # Build background slide video sequence
    slide_clips = []
    for path in slide_paths:
        clip = ImageClip(path).with_duration(duration_per_slide)
        slide_clips.append(clip)
        
    bg_sequence = concatenate_videoclips(slide_clips)
    bg_sequence = bg_sequence.with_duration(total_duration).without_audio()
    
    # 3. Create Foreground Avatar Sprite (positioned bottom right)
    avatar_path = generate_avatar_sprite()
    avatar_clip = ImageClip(avatar_path).with_duration(total_duration).resized(width=220)
    # Position bottom right (X: 780, Y: 1550)
    avatar_clip = avatar_clip.with_position((780, 1550))
    
    # 4. Create Main Subtitle / Hook Overlay (Hormozi-style bottom center)
    try:
        sub_clip = TextClip(
            text=script.hook, 
            font_size=55, 
            color='yellow', 
            size=(960, 400), 
            method='caption', 
            text_align='center', 
            font='Arial'
        ).with_duration(total_duration).with_position(('center', 1250))
    except Exception as e:
        logger.warning(f"Subtitle text clip fallback triggered: {e}")
        sub_clip = None
        
    # 5. Composite Layers (Background slides + Avatar + Subtitle + Audio)
    layers = [bg_sequence, avatar_clip]
    if sub_clip:
        layers.append(sub_clip)
        
    video = CompositeVideoClip(layers, size=(1080, 1920)).with_audio(audio_clip)
    
    output_filename = f"short_v2_{script.id}.mp4"
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    
    logger.info(f"Rendering V2 Multi-Layer video to {output_path} (Duration: {total_duration:.1f}s)...")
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
        duration=total_duration,
        status="rendered_v2"
    )
    session.add(prod_obj)
    script.status = "produced_v2"
    session.commit()
    session.close()
    
    logger.info(f"Successfully generated V2 Multi-Layer video at: {output_path}")
    return output_path

if __name__ == "__main__":
    render_video_v2()
