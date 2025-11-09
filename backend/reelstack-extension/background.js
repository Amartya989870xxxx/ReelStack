const BACKEND_URL = "https://6fb33232-de48-4b79-aa65-f2abcaf588cb-00-viufh4x47mwx.sisko.replit.dev";
const API_KEY = "my-secret-key-123";
const USER_ID = "demo_user";

chrome.runtime.onMessage.addListener(async (message, sender, sendResponse) => {
  if (message.action === "saveReel") {
    const { url } = message;
    try {
      const res = await fetch(`${BACKEND_URL}/api/v1/reel/add`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-api-key": API_KEY
        },
        body: JSON.stringify({ url, user_id: USER_ID })
      });

      const data = await res.json();
      if (data.reel_id) {
        await saveReelLocally(data.reel_id);
        chrome.notifications.create({
          type: "basic",
          iconUrl: "icons/icon128.png",
          title: "ReelStack",
          message: "✅ Saved to your memory!"
        });
      } else {
        chrome.notifications.create({
          type: "basic",
          iconUrl: "icons/icon128.png",
          title: "ReelStack",
          message: "❌ Failed to save. Try again."
        });
      }
    } catch (err) {
      console.error("Error saving reel:", err);
    }
  }
});

async function saveReelLocally(reelId) {
  const { savedReels = [] } = await chrome.storage.local.get("savedReels");
  savedReels.unshift(reelId);
  await chrome.storage.local.set({ savedReels: savedReels.slice(0, 10) }); // keep only last 10
}
