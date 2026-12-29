import requests
import json
from bs4 import BeautifulSoup

url = "https://www.tiktok.com/@funny_funny66066"

#Get your API key at https://app.hasdata.com/sign-up
api_key = "YOUR-API-KEY"
api_url = "https://api.hasdata.com/scrape/web"

payload = json.dumps({
    "url": url,
    "proxyType": "residential",
    "proxyCountry": "DE",
    "blockResources": False,
    "wait": 1000,
    "jsRendering": True
})

headers = {
    "Content-Type": "application/json",
    "x-api-key": api_key
}

# Send the request to HasData API
response = requests.post(api_url, headers=headers, data=payload)

# Parse the response as JSON
data = response.json()

# Extract content from the response
content_html = data.get("content")

# Parse HTML
soup = BeautifulSoup(content_html, "html.parser")

# Find the script with the JSON data
script = soup.find("script", id="__UNIVERSAL_DATA_FOR_REHYDRATION__")
if script:
    data = json.loads(script.string)
    
    # Extract user details from __DEFAULT_SCOPE__
    user_detail = data.get("__DEFAULT_SCOPE__", {}).get("webapp.user-detail")
    
    # Save only the user-detail section
    with open("tiktok_user_detail.json", "w", encoding="utf-8") as f:
        json.dump(user_detail, f, ensure_ascii=False, indent=4)