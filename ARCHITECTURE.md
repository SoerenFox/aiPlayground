# AI Faceless Social Media Automation System - Architecture & Blueprint

## System Overview
This project is an autonomous, end-to-end AI-driven Faceless Channel system for generating and publishing viral short-form videos (YouTube Shorts, TikTok, Instagram Reels). It operates with zero cost using open-source tools, local storage (SQLite), free APIs, and optional free trials for scheduling.

---

## 5 Modular Components

```
+---------------------------------------------------------------------------+
|                          1. Trend- & Nischen-Scanner                      |
|                 (modules/research: Reddit, Google Trends, RSS)            |
+---------------------------------------------------------------------------+
                                      |
                                      v
+---------------------------------------------------------------------------+
|                        2. Skript- & Prompt-Generator                      |
|                  (modules/content: LLM / DeepSeek / Gemini)               |
+---------------------------------------------------------------------------+
                                      |
                                      v
+---------------------------------------------------------------------------+
|                        3. Video-Produktions-Pipeline                      |
|        (modules/production: edge-tts, MoviePy/FFmpeg, Stock Fetcher)      |
+---------------------------------------------------------------------------+
                                      |
                                      v
+---------------------------------------------------------------------------+
|                        4. Multi-Plattform-Publisher                       |
|           (modules/distribution: YT API, TikTok, Local Export)            |
+---------------------------------------------------------------------------+
                                      |
                                      v
+---------------------------------------------------------------------------+
|                       5. Analytics- & Optimierungs-Loop                   |
|                  (modules/growth: Feedback loop & auto-tuning)            |
+---------------------------------------------------------------------------+
```

---

## Directory Structure
- `modules/research/`: Trend scanning and database storage.
- `modules/content/`: Script generation (hook, body, CTA, metadata).
- `modules/production/`: Voiceover (edge-tts), visual assets, video rendering (MoviePy/FFmpeg).
- `modules/distribution/`: Platform publishers and local export.
- `modules/growth/`: Analytics and feedback loop.
- `data/`: SQLite database storage (`faceless.db`).
- `output/`: Generated MP4 videos ready for publishing.
- `temp/`: Temporary audio/video assets.
