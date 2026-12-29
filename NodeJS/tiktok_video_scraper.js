const axios = require("axios");
const cheerio = require("cheerio");
const fs = require("fs");

const profileUrl = "https://www.tiktok.com/@funny_funny66066";

// Get your API key at https://app.hasdata.com/sign-up
const apiKey = "YOUR-API-KEY";
const apiUrl = "https://api.hasdata.com/scrape/web";

async function getSecUid() {
  const payload = {
    url: profileUrl,
    proxyType: "residential",
    proxyCountry: "DE",
    blockResources: false,
    wait: 1000,
    jsRendering: true
  };

  const response = await axios.post(apiUrl, payload, {
    headers: { "x-api-key": apiKey }
  });

  const $ = cheerio.load(response.data.content);
  const script = $('#__UNIVERSAL_DATA_FOR_REHYDRATION__').html();
  const raw = JSON.parse(script);

  return raw?.__DEFAULT_SCOPE__?.["webapp.user-detail"]?.userInfo?.user?.secUid;
}

async function fetchVideos() {
  const secUid = await getSecUid();
  if (!secUid) throw new Error("secUid not found");

  console.log("secUid:", secUid);

  const apiBase = "https://www.tiktok.com/api/post/item_list/";
  let cursor = 0;
  let result = [];
  let has_more = true;

  while (has_more) {
    const { data } = await axios.get(apiBase, {
      headers: { "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36", referer: profileUrl },
      params: {
        aid: "1988",
        count: "35",
        cursor,
        device_platform: "web_pc",
        secUid
      }
    });

    for (const item of data.itemList ?? []) {
      result.push({
        profileURL: profileUrl,
        id: item.id,
        desc: item.desc,
        createTime: item.createTime,
        video: item.video,
        stats: item.stats,
        music: item.music,
        textExtra: item.textExtra,
        challenges: (item.challenges || []).map(c => c.title)
      });
    }

    cursor = data.cursor || 0;
    has_more = !!data.hasMore;
    await new Promise(r => setTimeout(r, 500));
  }

  console.log("Collected videos:", result.length);
  fs.writeFileSync("videos_clean_full.json", JSON.stringify(result, null, 2));
}

fetchVideos();