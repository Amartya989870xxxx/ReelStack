document.addEventListener("DOMContentLoaded", async () => {
  // --- Cursor Logic ---
  const cursorDot = document.querySelector<HTMLElement>(".cursor-dot");
  const cursorOutline = document.querySelector<HTMLElement>(".cursor-outline");

  if (cursorDot && cursorOutline) {
    window.addEventListener("mousemove", (e) => {
      const posX = e.clientX;
      const posY = e.clientY;

      cursorDot.style.left = `${posX}px`;
      cursorDot.style.top = `${posY}px`;

      cursorOutline.animate(
        { left: `${posX}px`, top: `${posY}px` },
        { duration: 500, fill: "forwards" },
      );
    });

    const interactiveElements = document.querySelectorAll(
      'a, button, input[type="submit"], input[type="url"], select',
    );
    interactiveElements.forEach((el) => {
      el.addEventListener("mouseenter", () =>
        cursorOutline.classList.add("grow"),
      );
      el.addEventListener("mouseleave", () =>
        cursorOutline.classList.remove("grow"),
      );
    });
  }

  // --- Scroll Reveal ---
  const revealElements = document.querySelectorAll<HTMLElement>(".reveal");
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("active");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.1 },
  );
  revealElements.forEach((el) => observer.observe(el));

  // --- View Switch ---
  const landingPage = document.getElementById("landing-page");
  const dashboardPage = document.getElementById("dashboard-page");
  const openButtons = document.querySelectorAll(
    '[data-action="open-dashboard"]',
  );
  const closeButtons = document.querySelectorAll(
    '[data-action="close-dashboard"]',
  );

  const showDashboard = () => {
    if (landingPage && dashboardPage) {
      landingPage.classList.add("hidden");
      dashboardPage.classList.remove("hidden");
      window.scrollTo(0, 0);
      loadVideosFromBackend();
    }
  };

  const showLandingPage = () => {
    if (landingPage && dashboardPage) {
      landingPage.classList.remove("hidden");
      dashboardPage.classList.add("hidden");
      window.scrollTo(0, 0);
    }
  };

  openButtons.forEach((b) => b.addEventListener("click", showDashboard));
  closeButtons.forEach((b) => b.addEventListener("click", showLandingPage));

  // --- Backend Config ---
  const API_URL =
    "https://6fb33232-de48-4b79-aa65-f2abcaf588cb-00-viufh4x47mwx.sisko.replit.dev";
  const API_KEY = "my-secret-key-123";
  const USER_ID = "demo_user";

  // --- Dashboard Logic ---
  const addVideoForm = document.getElementById("add-video-form");
  const videoUrlInput = document.getElementById(
    "video-url-input",
  ) as HTMLInputElement;
  const videoNotesInput = document.getElementById(
    "video-notes-input",
  ) as HTMLTextAreaElement;
  const videoGrid = document.getElementById("video-grid");
  const saveButton = addVideoForm?.querySelector(
    'button[type="submit"]',
  ) as HTMLButtonElement;
  const sortDropdown = document.getElementById(
    "sort-videos",
  ) as HTMLSelectElement;
  const searchInput = document.getElementById(
    "search-input",
  ) as HTMLInputElement;

  type Video = {
    id: number;
    url: string;
    title: string;
    description: string;
    thumbnail: string;
    platform: string;
    tags: string[];
    author?: string;
    savedAt: string;
    notes?: string;
  };

  let videos: Video[] = [];
  let currentSort = "date_desc";
  let searchQuery = "";

  const deleteVideo = (id: number) => {
    if (confirm("Are you sure you want to delete this video?")) {
      videos = videos.filter((v) => v.id !== id);
      renderVideos();
    }
  };

  const renderVideos = () => {
    if (!videoGrid) return;
    videoGrid.innerHTML = "";

    let filteredVideos = videos;
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      filteredVideos = videos.filter(
        (v) =>
          v.title.toLowerCase().includes(q) ||
          v.description.toLowerCase().includes(q) ||
          v.tags.some((t) => t.toLowerCase().includes(q)) ||
          v.platform.toLowerCase().includes(q),
      );
    }

    if (filteredVideos.length === 0) {
      videoGrid.innerHTML = `<p class="text-gray-500 col-span-full text-center">${
        searchQuery
          ? "No results found."
          : "Your saved videos will appear here."
      }</p>`;
      return;
    }

    let sorted = [...filteredVideos];
    switch (currentSort) {
      case "date_asc":
        sorted.sort((a, b) => a.id - b.id);
        break;
      case "title_asc":
        sorted.sort((a, b) => a.title.localeCompare(b.title));
        break;
      case "title_desc":
        sorted.sort((a, b) => b.title.localeCompare(a.title));
        break;
      case "platform_asc":
        sorted.sort((a, b) => a.platform.localeCompare(b.platform));
        break;
      default:
        sorted.sort((a, b) => b.id - a.id);
    }

    sorted.forEach((v) => {
      const card = document.createElement("div");
      card.className =
        "bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-2xl transition-all transform hover:-translate-y-1";
      const tagsHTML =
        v.tags.length > 0
          ? v.tags
              .map(
                (t) =>
                  `<span class="inline-block bg-gradient-to-r from-blue-500 to-purple-500 text-white text-xs px-3 py-1 rounded-full">${t}</span>`,
              )
              .join(" ")
          : '<span class="inline-block bg-gray-200 text-gray-600 text-xs px-3 py-1 rounded-full">No tags</span>';

      const desc =
        v.description.length > 100
          ? v.description.slice(0, 100) + "..."
          : v.description;

      card.innerHTML = `
        <div class="relative aspect-video bg-gray-200">
          <img src="${v.thumbnail}" alt="${v.title}" class="w-full h-full object-cover" 
          onerror="this.src='https://via.placeholder.com/400x225?text=No+Thumbnail'">
          <div class="absolute top-3 right-3">
            <span class="bg-black bg-opacity-80 text-white text-xs px-3 py-1.5 rounded-full">${v.platform}</span>
          </div>
        </div>
        <div class="p-5">
          <h4 class="font-bold text-lg mb-2">${v.title}</h4>
          <p class="text-sm text-gray-700 mb-4">${desc}</p>
          <div class="flex flex-wrap gap-2 mb-4">${tagsHTML}</div>
          <div class="flex gap-2">
            <a href="${v.url}" target="_blank" class="flex-1 text-center bg-gradient-to-r from-orange-500 to-red-500 text-white text-sm font-semibold px-4 py-2.5 rounded-lg">Watch</a>
            <button onclick="window.deleteVideo(${v.id})" class="bg-red-500 text-white text-sm font-semibold px-4 py-2.5 rounded-lg">Delete</button>
          </div>
          <div class="mt-3 pt-3 border-t border-gray-200 text-xs text-gray-500">Saved ${v.savedAt}</div>
        </div>`;
      videoGrid.appendChild(card);
    });
  };

  // --- Load Videos ---
  const loadVideosFromBackend = async () => {
    if (!videoGrid) return;

    // Add loader
    videoGrid.innerHTML = `
      <div class="col-span-full text-center py-10 text-gray-600">
        <svg class="animate-spin mx-auto mb-2 h-6 w-6 text-blue-500" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
        </svg>
        <p>Waking up backend... (Replit servers may sleep)</p>
      </div>
    `;

    // First check if backend is awake
    let backendReady = false;
    for (let attempt = 0; attempt < 10; attempt++) {
      try {
        const health = await fetch(`${API_URL}/api/v1/health`);
        if (health.ok) {
          backendReady = true;
          break;
        }
      } catch (_) {
        // ignore, retry later
      }
      await new Promise((r) => setTimeout(r, 3000)); // wait 3 sec
    }

    if (!backendReady) {
      videoGrid.innerHTML = `
        <p class="text-yellow-500 col-span-full text-center">
          ⚠️ Backend taking longer than usual to wake up. Please try again shortly.
        </p>`;
      return;
    }

    // Now actually load data
    try {
      const response = await fetch(
        `${API_URL}/api/v1/reels?user_id=${USER_ID}`,
        {
          headers: { "x-api-key": API_KEY },
        },
      );
      const data = await response.json();

      if (data.reels) {
        videos = data.reels.map((r: any) => {
          const isLocalThumbnail = r.thumbnail_url && r.thumbnail_url.startsWith("/tmp/");
          const fullThumbnailUrl = isLocalThumbnail
            ? `${API_URL}${r.thumbnail_url}`
            : r.thumbnail_url || "https://via.placeholder.com/400x225?text=No+Thumbnail";

          return {
            id: parseInt(r.reel_id?.split("_")[1]) || Date.now(),
            url: r.url,
            title: r.title || "Untitled",
            description: r.summary || "No description yet",
            thumbnail: fullThumbnailUrl,
            platform: r.platform || "Web",
            tags: r.keywords || [],
            author: r.creator_name,
            savedAt: new Date(r.created_at).toLocaleDateString("en-US", {
              month: "short",
              day: "numeric",
              year: "numeric",
            }),
            notes: r.notes,
          };
        });
        renderVideos();
      } else {
        videoGrid.innerHTML = `<p class="text-gray-500 col-span-full text-center">No videos found for this user.</p>`;
      }
    } catch (error) {
      console.error("Backend still unreachable:", error);
      videoGrid.innerHTML = `
        <p class="text-yellow-600 col-span-full text-center">
          ⚠️ Backend still starting up. Try reloading the page in a few seconds.
        </p>`;
    }
  };

  // --- Add Video (with wait for summarization) ---
  const addVideo = async (url: string, notes?: string) => {
    if (saveButton) {
      saveButton.disabled = true;
      saveButton.textContent = "Saving to backend...";
    }

    try {
      const addRes = await fetch(`${API_URL}/api/v1/reel/add`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-api-key": API_KEY },
        body: JSON.stringify({ url, user_id: USER_ID, notes: notes || null }),
      });

      const addData = await addRes.json();
      if (!addData.reel_id) throw new Error("No reel_id returned");

      if (saveButton) saveButton.textContent = "Summarizing with AI...";

      const processRes = await fetch(`${API_URL}/api/v1/reel/process`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-api-key": API_KEY },
        body: JSON.stringify({ reel_id: addData.reel_id }),
      });

      // Wait up to 60 seconds for AI to complete
      for (let i = 0; i < 20; i++) {
        await new Promise((r) => setTimeout(r, 3000));
        const check = await fetch(`${API_URL}/api/v1/reel/${addData.reel_id}`, {
          headers: { "x-api-key": API_KEY },
        });
        const data = await check.json();
        if (data.summary) break;
      }

      await loadVideosFromBackend();

      if (saveButton) {
        saveButton.textContent = "✓ Saved!";
        saveButton.classList.add("bg-green-500");
        setTimeout(() => {
          saveButton.textContent = "Save Video";
          saveButton.classList.remove("bg-green-500");
        }, 2000);
      }
    } catch (err) {
      console.error(err);
      alert("⚠️ Error saving video. Backend may still be processing.");
    } finally {
      if (saveButton) saveButton.disabled = false;
    }
  };

  // --- Form and Search Handlers ---
  if (addVideoForm) {
    addVideoForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const url = videoUrlInput?.value.trim();
      if (url) {
        const notes = videoNotesInput?.value || "";
        await addVideo(url, notes);
        videoUrlInput.value = "";
        if (videoNotesInput) videoNotesInput.value = "";
      }
    });
  }

  if (sortDropdown) {
    sortDropdown.addEventListener("change", () => {
      currentSort = sortDropdown.value;
      renderVideos();
    });
  }

  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      searchQuery = (e.target as HTMLInputElement).value;
      renderVideos();
    });
  }

  // --- Clear Search Button Logic ---
  const clearSearchBtn = document.getElementById("clear-search-btn");

  if (clearSearchBtn) {
    clearSearchBtn.addEventListener("click", async () => {
      // Reset input value
      if (searchInput) searchInput.value = "";

      // Reset search query variable
      searchQuery = "";

      // Show temporary loader UI
      if (videoGrid)
        videoGrid.innerHTML = `
          <div class="col-span-full text-center text-gray-500 py-6">
            <svg class="animate-spin h-6 w-6 text-gray-400 mx-auto mb-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
            </svg>
            <p>Loading all videos...</p>
          </div>`;

      try {
        await loadVideosFromBackend();
        renderVideos();
      } catch (err) {
        console.error("Failed to reload videos:", err);
        if (videoGrid) 
          videoGrid.innerHTML = `
            <p class="text-red-500 col-span-full text-center">Failed to reload videos. Please refresh the page.</p>`;
      }
    });
  }

  // --- AI Search Button Logic ---
  const aiSearchBtn = document.getElementById("ai-search-btn");

  if (aiSearchBtn) {
    aiSearchBtn.addEventListener("click", async () => {
      const query = searchInput?.value.trim();
      if (!query) return alert("Enter something to search!");

      // Clear search input and local query to prevent filtering AI results
      if (searchInput) searchInput.value = "";
      searchQuery = "";

      // Show temporary loading UI
      if (videoGrid)
        videoGrid.innerHTML = `
          <div class="col-span-full text-center text-gray-500 py-6">
            <svg class="animate-spin h-6 w-6 text-purple-500 mx-auto mb-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
            </svg>
            <p>Searching with AI...</p>
          </div>`;

      try {
        const res = await fetch(
          `${API_URL}/api/v1/search/ai?query=${encodeURIComponent(query)}&user_id=${USER_ID}`,
          {
            method: "POST",
            headers: { "x-api-key": API_KEY },
          },
        );

        const data = await res.json();

        if (data.reels && data.reels.length > 0) {
          // Replace local videos list with AI results
          videos = data.reels.map((r: any, i: number) => {
            const isLocalThumbnail = r.thumbnail_url && r.thumbnail_url.startsWith("/tmp/");
            const fullThumbnailUrl = isLocalThumbnail
              ? `${API_URL}${r.thumbnail_url}`
              : r.thumbnail_url || "https://via.placeholder.com/400x225?text=No+Thumbnail";

            return {
              id: i,
              reel_id: r.reel_id,
              url: r.url,
              title: r.title || "Untitled",
              description: r.summary || "No description available",
              thumbnail: fullThumbnailUrl,
              platform: r.platform || "Web",
              tags: r.keywords || [],
              author: r.creator_name,
              savedAt: new Date(r.created_at).toLocaleDateString("en-US", {
                month: "short",
                day: "numeric",
                year: "numeric",
              }),
            };
          });
          renderVideos();
        } else {
          videoGrid!.innerHTML = `
            <p class="text-gray-500 col-span-full text-center py-10">
              🤖 No relevant results found for "<strong>${query}</strong>"
            </p>`;
        }
      } catch (error) {
        console.error("AI Search failed:", error);
        videoGrid!.innerHTML = `
          <p class="text-red-500 col-span-full text-center py-10">
            AI Search failed. Please try again later.
          </p>`;
      }
    });
  }

  // Optional: Ctrl + Enter triggers AI Search
  searchInput?.addEventListener("keydown", (e) => {
    if (e.ctrlKey && e.key === "Enter") aiSearchBtn?.click();
  });

  (window as any).deleteVideo = deleteVideo;
  renderVideos();
});
