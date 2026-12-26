import os
import requests
from dotenv import load_dotenv
from loguru import logger

load_dotenv()
PIXABAY_KEY = os.getenv("PIXABAY_API_KEY")

def fetch_pixabay_video(query: str = "technology artificial intelligence", output_path: str = "temp/stock.mp4") -> str:
    """
    Fetches a vertical 9:16 or high-resolution stock video from Pixabay using the free API.
    """
    if not PIXABAY_KEY or PIXABAY_KEY == "your_pixabay_api_key_here":
        logger.warning("Pixabay API key not configured. Skipping stock video fetch.")
        return None
        
    logger.info(f"Searching Pixabay stock videos for: '{query}'")
    url = f"https://pixabay.com/api/videos/?key={PIXABAY_KEY}&q={requests.utils.quote(query)}&orientation=vertical&per_page=3"
    
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            hits = data.get("hits", [])
            if hits:
                # Get the medium/large video URL
                video_url = hits[0].get("videos", {}).get("medium", {}).get("url")
                if not video_url:
                    video_url = hits[0].get("videos", {}).get("small", {}).get("url")
                    
                if video_url:
                    logger.info(f"Downloading stock video from Pixabay...")
                    v_resp = requests.get(video_url, stream=True, timeout=15)
                    if v_resp.status_code == 200:
                        os.makedirs(os.path.dirname(output_path), exist_ok=True)
                        with open(output_path, "wb") as f:
                            for chunk in v_resp.iter_content(chunk_size=8192):
                                f.write(chunk)
                        logger.info(f"Stock video downloaded successfully to {output_path}")
                        return output_path
        else:
            logger.error(f"Pixabay API error: {resp.status_code} - {resp.text}")
    except Exception as e:
        logger.error(f"Exception while fetching Pixabay stock video: {e}")
        
    return None

if __name__ == "__main__":
    fetch_pixabay_video()
