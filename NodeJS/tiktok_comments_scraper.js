const axios = require("axios");
const fs = require("fs");

const videoIds = ["7518505042194861325", "7501766490077678891"]; // Target videos
const count = 50; // Comments per page

const headers = {
  "user-agent": "Mozilla/5.0"
};

async function fetchComments(videoId, count = 50) {
  let cursor = 0;
  const results = [];

  while (true) {
    const url = `https://www.tiktok.com/api/comment/list/?aid=1988&aweme_id=${videoId}&count=${count}&cursor=${cursor}`;

    const resp = await axios.get(url, { headers }).catch(() => null);
    if (!resp || !resp.data) break;

    const data = resp.data;
    const newComments = data.comments || [];
    if (newComments.length === 0) break;

    for (const c of newComments) {
      const u = c.user || {};
      results.push({
        video_id: videoId,
        comment_id: c.cid,
        text: c.text,
        likes: c.digg_count,
        language: c.comment_language,
        timestamp: c.create_time,
        author: {
          name: u.nickname,
          username: u.unique_id,
          user_id: u.uid,
          avatar: u.avatar_thumb?.url_list?.[0] ?? null
        }
      });
    }

    if (!data.has_more) break;
    cursor = data.cursor || 0;
    await new Promise(r => setTimeout(r, 1500)); // avoid rate-limits
  }

  return results;
}

(async () => {
  let allComments = [];

  for (const vid of videoIds) {
    console.log(`Fetching comments for video ${vid}...`);
    const list = await fetchComments(vid, count);
    allComments = allComments.concat(list);
    console.log(`  → Got ${list.length} comments`);
  }

  fs.writeFileSync("comments.json", JSON.stringify(allComments, null, 2), "utf-8");
  console.log(`\nSaved ${allComments.length} comments → comments.json`);
})();
