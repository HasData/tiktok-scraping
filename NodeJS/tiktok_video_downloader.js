// EXTRACT THE VIDEO LIST FIRST!
// Use your TikTok video scraper to generate videos_clean_full.json.
// This script only downloads videos listed in that file.

const axios = require("axios");
const fs = require("fs");
const path = require("path");

const DOWNLOAD_FOLDER = "tiktok_videos";
if (!fs.existsSync(DOWNLOAD_FOLDER)) fs.mkdirSync(DOWNLOAD_FOLDER);

async function downloadVideo(url, filename) {
  try {
    const response = await axios.get(url, {
      responseType: "stream",
      headers: {
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "accept": "*/*",
        "referer": "https://www.tiktok.com"
      }
    });

    const filePath = path.join(DOWNLOAD_FOLDER, filename);
    const writer = fs.createWriteStream(filePath);

    response.data.pipe(writer);

    await new Promise((resolve, reject) => {
      writer.on("finish", resolve);
      writer.on("error", reject);
    });

    console.log(`[OK] ${filename} downloaded`);
  } catch (err) {
    console.log(`[ERROR] ${filename} failed: ${err.message}`);
  }
}

const videos = JSON.parse(fs.readFileSync("videos_clean_full.json", "utf-8"));

(async () => {
  for (const video of videos) {
    const url = video.downloadAddr;
    const id = video.id;

    if (url) {
      await downloadVideo(url, `${id}.mp4`);
    } else {
      console.log(`[WARN] No download link for video ${id}`);
    }
  }
})();
