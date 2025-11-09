const BACKEND_URL = "https://6fb33232-de48-4b79-aa65-f2abcaf588cb-00-viufh4x47mwx.sisko.replit.dev";
const API_KEY = "my-secret-key-123";

async function loadReels() {
  const { savedReels = [] } = await chrome.storage.local.get("savedReels");
  const listEl = document.getElementById("reel-list");
  listEl.innerHTML = "";

  if (savedReels.length === 0) {
    listEl.innerHTML = "<li>No reels saved yet.</li>";
    return;
  }

  for (const id of savedReels) {
    try {
      const res = await fetch(`${BACKEND_URL}/api/v1/reel/${id}`, {
        headers: { "x-api-key": API_KEY }
      });
      const reel = await res.json();

      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = reel.url || "#";
      a.textContent = reel.summary
        ? `📝 ${reel.summary.slice(0, 60)}...`
        : reel.url;
      a.target = "_blank";
      li.appendChild(a);
      listEl.appendChild(li);
    } catch {
      // fallback to ID if fetch fails
      const li = document.createElement("li");
      li.textContent = id;
      listEl.appendChild(li);
    }
  }
}

document.addEventListener("DOMContentLoaded", loadReels);
