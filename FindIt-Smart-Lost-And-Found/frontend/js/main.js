const menuBtn = document.getElementById("menuBtn");
const navLinks = document.querySelector(".nav-links");

if (menuBtn && navLinks) {
  menuBtn.addEventListener("click", function () {
    navLinks.classList.toggle("show");
    const icon = menuBtn.querySelector("i");
    if (navLinks.classList.contains("show")) {
      icon.classList.replace("fa-bars", "fa-xmark");
    } else {
      icon.classList.replace("fa-xmark", "fa-bars");
    }
  });
}

const searchForm = document.getElementById("searchForm");
const searchInput = document.getElementById("searchInput");
const itemsGrid = document.getElementById("itemsGrid");
const noResults = document.getElementById("noResults");

const FALLBACK_IMG = "https://images.unsplash.com/photo-1586769852044-692d6e3703f0?auto=format&fit=crop&w=400&q=80";

function renderCards(items) {
  if (!itemsGrid) return;
  if (!items || items.length === 0) {
    itemsGrid.innerHTML = "";
    if (noResults) noResults.style.display = "block";
    return;
  }
  if (noResults) noResults.style.display = "none";

  itemsGrid.innerHTML = items.slice(0, 8).map(item => {
    currentItemsMap[item.id] = item;
    const typeClass = item.item_type === "found" ? "found" : "lost";
    const typeLabel = item.item_type === "found" ? "Found" : "Lost";
    const imgSrc = item.image_url || FALLBACK_IMG;
    const btnText = item.item_type === "found" ? "Claim / Contact" : "I Found This";

    return `
      <div class="item-card" data-name="${(item.item_name + " " + item.location + " " + item.category).toLowerCase()}">
        <img src="${imgSrc}" alt="${item.item_name}" onerror="this.src='${FALLBACK_IMG}'">
        <div class="item-info">
          <h3>${item.item_name}</h3>
          <p><i class="fa-solid fa-location-dot"></i> ${item.location}</p>
          <p><i class="fa-regular fa-calendar"></i> ${item.event_date || "Recent"}</p>
          <button type="button" class="claim-btn" onclick="openClaimModal(${item.id})">
            <i class="fa-solid fa-handshake"></i> ${btnText}
          </button>
        </div>
        <span class="status ${typeClass}">${typeLabel}</span>
      </div>
    `;
  }).join("");
}

async function fetchRecentItems(query = "") {
  try {
    const url = query ? `/api/items?q=${encodeURIComponent(query)}` : "/api/items";
    const res = await fetch(url);
    if (!res.ok) throw new Error("Backend unavailable");
    const data = await res.json();
    if (data.success) {
      renderCards(data.items);
    }
  } catch (err) {
    if (noResults) {
      noResults.textContent = "Unable to connect to backend server. Make sure Flask (python backend/app.py) is running.";
      noResults.style.display = "block";
    }
  }
}

if (searchForm) {
  searchForm.addEventListener("submit", function (e) {
    e.preventDefault();
    fetchRecentItems(searchInput.value.trim());
  });
}

if (searchInput) {
  searchInput.addEventListener("input", function () {
    if (searchInput.value.trim() === "") {
      fetchRecentItems("");
    }
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  fetchRecentItems();
  try {
    const res = await fetch("/api/auth/me");
    const data = await res.json();
    const authBtn = document.getElementById("authNavBtn");
    if (data.authenticated && authBtn) {
      authBtn.innerHTML = `<i class="fa-solid fa-user"></i> ${data.user.full_name}`;
    }
  } catch (_) {}
});
