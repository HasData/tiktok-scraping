# EXTRACT THE VIDEO LIST FIRST!
# Run your TikTok video metadata scraper before using this downloader.
# This script only downloads videos from videos_clean_full.json

import json
import requests
import os

DOWNLOAD_FOLDER = "tiktok_videos"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def download_video(url, filename):
    try:
        headers = {
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "accept": "*/*",
            "referer": "https://www.tiktok.com",
        }
        response = requests.get(url, headers=headers, stream=True)
        response.raise_for_status()

        filepath = os.path.join(DOWNLOAD_FOLDER, filename)
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        print(f"[OK] {filename} downloaded")
    except Exception as e:
        print(f"[ERROR] {filename} failed: {e}")

with open("videos_clean_full.json", "r", encoding="utf-8") as f:
    videos = json.load(f)

for video in videos:
    url = video.get("downloadAddr")
    vid = video.get("id")
    if url:
        download_video(url, f"{vid}.mp4")
    else:
        print(f"[WARN] No download link for video {vid}")
