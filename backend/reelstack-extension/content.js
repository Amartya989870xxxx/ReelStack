(function () {
  // Avoid multiple insertions
  if (document.getElementById("reelstack-save-checkbox")) return;

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.id = "reelstack-save-checkbox";
  checkbox.title = "📌 Save to ReelStack";
  checkbox.style.position = "fixed";
  checkbox.style.bottom = "20px";
  checkbox.style.right = "20px";
  checkbox.style.zIndex = "999999";
  checkbox.style.width = "24px";
  checkbox.style.height = "24px";
  checkbox.style.cursor = "pointer";

  document.body.appendChild(checkbox);

  checkbox.addEventListener("change", async () => {
    if (checkbox.checked) {
      const currentUrl = window.location.href;
      chrome.runtime.sendMessage({ action: "saveReel", url: currentUrl });
    }
  });
})();
