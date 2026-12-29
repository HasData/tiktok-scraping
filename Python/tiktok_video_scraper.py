import requests
import json
import time
from bs4 import BeautifulSoup

profile_url = "https://www.tiktok.com/@funny_funny66066"  # Target account URL

# Get your API key at https://app.hasdata.com/sign-up
api_key = "YOUR-API-KEY"
api_url = "https://api.hasdata.com/scrape/web"

# Payload for HasData (same as previous script)
payload = {
    "url": profile_url,
    "proxyType": "residential",
    "proxyCountry": "DE",
    "blockResources": False,
    "wait": 1000,
    "jsRendering": True
}

# Send request through HasData rendering (avoids TikTok blocking)
response = requests.post(api_url, headers={"x-api-key": api_key}, json=payload)
data = response.json()
content_html = data.get("content")

# Parse rendered HTML
soup = BeautifulSoup(content_html, "html.parser")
script = soup.find("script", id="__UNIVERSAL_DATA_FOR_REHYDRATION__")

if not script or not script.string:
    raise SystemExit("Could not find user JSON script.")

raw = json.loads(script.string)

# Extract secUid
secuid = raw.get("__DEFAULT_SCOPE__", {}) \
            .get("webapp.user-detail", {}) \
            .get("userInfo", {}) \
            .get("user", {}) \
            .get("secUid")

if not secuid:
    raise SystemExit("secUid not found in parsed HTML.")

print("secUid:", secuid)

# TikTok item_list API (public)
api_base = "https://www.tiktok.com/api/post/item_list/"
headers = {
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
    "accept": "*/*",
    "referer": profile_url,
}

result = []
cursor = 0
has_more = True

while has_more:
    params = {
        "aid": "1988",
        "count": "35",
        "cursor": cursor,
        "device_platform": "web_pc",
        "secUid": secuid,
    }

    r = requests.get(api_base, headers=headers, params=params)
    try:
        data = r.json()
    except ValueError:
        print("Non-JSON response. Stopping.")
        break

    for item in data.get("itemList", []):
        video = {
            "profileURL": profile_url,
            "id": item.get("id"),
            "desc": item.get("desc"),
            "createTime": item.get("createTime"),
            "duration": item.get("video", {}).get("duration"),
            "cover": item.get("video", {}).get("cover"),
            "originCover": item.get("video", {}).get("originCover"),
            "dynamicCover": item.get("video", {}).get("dynamicCover"),
            "playAddr": item.get("video", {}).get("playAddr"),
            "downloadAddr": item.get("video", {}).get("downloadAddr"),
            "videoID": item.get("video", {}).get("videoID"),
            "width": item.get("video", {}).get("width"),
            "height": item.get("video", {}).get("height"),
            "size": item.get("video", {}).get("size"),
            "definition": item.get("video", {}).get("definition"),
            "ratio": item.get("video", {}).get("ratio"),
            "videoQuality": item.get("video", {}).get("videoQuality"),
            "stats": item.get("stats", {}),
            "music": item.get("music", {}),
            "textExtra": item.get("textExtra", []),
            "challenges": [ch.get("title") for ch in item.get("challenges", [])],
        }
        result.append(video)

    cursor = data.get("cursor", 0)
    has_more = bool(data.get("hasMore", False))
    time.sleep(0.5)  # avoid rate-limits

print("Collected videos:", len(result))

with open("videos_clean_full.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
