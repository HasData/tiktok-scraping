import requests
import json
import time

# List of TikTok video IDs to fetch comments from
video_ids = ["7518505042194861325", "7501766490077678891"]

# How many comments per request
count = 50  

headers = {
    "user-agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/141.0.0.0 Safari/537.36"
    )
}

comments = []

def fetch_comments(video_id, count=50):
    """Fetch all comments for one video, using pagination."""
    cursor = 0
    all_comments = []

    while True:
        url = (
            f"https://www.tiktok.com/api/comment/list/"
            f"?aid=1988&aweme_id={video_id}&count={count}&cursor={cursor}"
        )
        resp = requests.get(url, headers=headers)
        try:
            data = resp.json()
        except ValueError:
            print(f"[!] Non-JSON response for video {video_id} (status {resp.status_code})")
            break

        # If no comments found
        new_comments = data.get("comments", [])
        if not new_comments:
            break

        for c in new_comments:
            user = c.get("user", {})
            all_comments.append({
                "video_id": video_id,
                "comment_id": c.get("cid"),
                "text": c.get("text"),
                "likes": c.get("digg_count"),
                "language": c.get("comment_language"),
                "timestamp": c.get("create_time"),
                "author": {
                    "name": user.get("nickname"),
                    "username": user.get("unique_id"),
                    "user_id": user.get("uid"),
                    "avatar": (
                        user.get("avatar_thumb", {}).get("url_list", [None])[0]
                    ),
                },
            })

        # Pagination check
        if not data.get("has_more"):
            break

        cursor = data.get("cursor", 0)
        time.sleep(1.5)  # be nice to the server

    return all_comments


# Main loop
for vid in video_ids:
    print(f"Fetching comments for video {vid}...")
    video_comments = fetch_comments(vid, count)
    comments.extend(video_comments)
    print(f"  → Got {len(video_comments)} comments")

# Save all comments
with open("comments.json", "w", encoding="utf-8") as f:
    json.dump(comments, f, ensure_ascii=False, indent=2)

print(f"\nSaved {len(comments)} comments to comments.json")