import json
from playwright.sync_api import sync_playwright

keyword = "cat funny video"  # search query
search_url = f"https://www.tiktok.com/search?q={keyword}"

def extract_useful_data(api_response):
    # extract only useful fields from TikTok API response
    useful = []
    data_list = api_response.get("data", [])

    for entry in data_list:
        item = entry.get("item", {})
        video = item.get("video", {})
        author = item.get("author", {})
        music = item.get("music", {})
        stats = item.get("stats", {})
        hashtags = [
            tag.get("hashtagName")
            for tag in item.get("textExtra", [])
            if tag.get("hashtagName")
        ]

        useful.append({
            "id": item.get("id"),
            "desc": item.get("desc"),
            "createTime": item.get("createTime"),
            "video_url": video.get("playAddr"),
            "cover": video.get("cover"),
            "author_name": author.get("nickname"),
            "author_id": author.get("id"),
            "author_uniqueId": author.get("uniqueId"),
            "author_avatar": author.get("avatarThumb"),
            "music_title": music.get("title"),
            "music_author": music.get("authorName"),
            "hashtags": hashtags,
            "stats": {
                "likes": stats.get("diggCount"),
                "comments": stats.get("commentCount"),
                "shares": stats.get("shareCount"),
                "plays": stats.get("playCount"),
                "favorites": stats.get("collectCount")
            }
        })
    return useful

def run(playwright):
    # visible browser for debugging
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    api_response = None

    # capture TikTok Search API calls
    def handle_response(response):
        nonlocal api_response
        if "api/search/general/full/" in response.url:
            try:
                api_response = response.json()
            except Exception:
                pass

    page.on("response", handle_response)

    page.goto(search_url, timeout=60000)
    page.wait_for_timeout(10000)  # allow time for API to fire

    if api_response:
        useful_data = extract_useful_data(api_response)

        with open("search_clean.json", "w", encoding="utf-8") as f:
            json.dump(useful_data, f, ensure_ascii=False, indent=2)

    browser.close()

with sync_playwright() as playwright:
    run(playwright)