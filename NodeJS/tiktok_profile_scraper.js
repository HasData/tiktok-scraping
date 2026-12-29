const axios = require("axios");
const cheerio = require("cheerio");
const fs = require("fs");

const targetUrl = "https://www.tiktok.com/@funny_funny66066";

// Get your API key at https://app.hasdata.com/sign-up
const apiKey = "YOUR-API-KEY";
const apiUrl = "https://api.hasdata.com/scrape/web";

const payload = {
  url: targetUrl,
  proxyType: "residential",
  proxyCountry: "DE",
  blockResources: false,
  wait: 1000,
  jsRendering: true
};

async function scrape() {
  try {
    const response = await axios.post(apiUrl, payload, {
      headers: {
        "Content-Type": "application/json",
        "x-api-key": apiKey
      }
    });

    const contentHtml = response.data.content;
    const $ = cheerio.load(contentHtml);

    const script = $('#__UNIVERSAL_DATA_FOR_REHYDRATION__').html();

    if (script) {
      const parsed = JSON.parse(script);
      const userDetail =
        parsed?.__DEFAULT_SCOPE__?.["webapp.user-detail"] || null;

      fs.writeFileSync(
        "tiktok_user_detail.json",
        JSON.stringify(userDetail, null, 4),
        "utf-8"
      );

      console.log("Saved: tiktok_user_detail.json");
    } else {
      console.log("User data script not found.");
    }
  } catch (err) {
    console.error("Error:", err.response?.data || err.message);
  }
}

scrape();