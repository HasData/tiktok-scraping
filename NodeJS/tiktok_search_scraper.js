const { chromium } = require("playwright");
const fs = require("fs");

const keyword = "cat funny video"; // search query
const searchUrl = `https://www.tiktok.com/search?q=${keyword}`;

function extractUsefulData(apiResponse) {
  const useful = [];
  const dataList = apiResponse?.data || [];

  for (const entry of dataList) {
    const item = entry.item || {};
    const video = item.video || {};
    const author = item.author || {};
    const music = item.music || {};
    const stats = item.stats || {};
    const hashtags = (item.textExtra || [])
      .map(h => h.hashtagName)
      .filter(Boolean);

    useful.push({
      id: item.id,
      desc: item.desc,
      createTime: item.createTime,
      video_url: video.playAddr,
      cover: video.cover,
      author_name: author.nickname,
      author_id: author.id,
      author_uniqueId: author.uniqueId,
      author_avatar: author.avatarThumb,
      music_title: music.title,
      music_author: music.authorName,
      hashtags,
      stats: {
        likes: stats.diggCount,
        comments: stats.commentCount,
        shares: stats.shareCount,
        plays: stats.playCount,
        favorites: stats.collectCount
      }
    });
  }

  return useful;
}

(async () => {
  // visible browser for debugging
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();

  let apiResponse = null;

  page.on("response", async (response) => {
    if (response.url().includes("api/search/general/full/")) {
      try {
        apiResponse = await response.json();
      } catch {}
    }
  });

  await page.goto(searchUrl, { timeout: 60000 });
  await page.waitForTimeout(10000); // wait for API to load results

  if (apiResponse) {
    const usefulData = extractUsefulData(apiResponse);
    fs.writeFileSync("search_clean.json", JSON.stringify(usefulData, null, 2));
    console.log("Saved search_clean.json");
  }

  await browser.close();
})();