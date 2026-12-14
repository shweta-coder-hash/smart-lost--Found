const allItemsGrid = document.getElementById("allItemsGrid");
const noResults = document.getElementById("noResults");
const filterSearch = document.getElementById("filterSearch");
const filterType = document.getElementById("filterType");
const pageHeading = document.getElementById("pageHeading");

const FALLBACK_IMG = "https://images.unsplash.com/photo-1586769852044-692d6e3703f0?auto=format&fit=crop&w=400&q=80";

async function loadItems() {
  const q = filterSearch.value.trim();
  const type = filterType.value;

  if (type === "lost") {
    pageHeading.innerHTML = '<i class="fa-regular fa-face-frown"></i> Lost Items';
  } else if (type === "found") {
    pageHeading.innerHTML = '<i class="fa-solid fa-circle-check"></i> Found Items';
  } else {
    pageHeading.innerHTML = '<i class="fa-solid fa-list"></i> Active Reported Items';
  }

  try {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (type) params.set("type", type);

    const res = await fetch(`/api/items?${params.toString()}`);
    if (!res.ok) throw new Error("Server error");
    const data = await res.json();

    if (!data.success || data.items.length === 0) {
      allItemsGrid.innerHTML = "";
      noResults.textContent = "No active items found matching your filter.";
      noResults.style.display = "block";
      return;
    }

    noResults.style.display = "none";
    allItemsGrid.innerHTML = data.items.map(item => {
      currentItemsMap[item.id] = item;
      const typeClass = item.item_type === "found" ? "found" : "lost";
      const typeLabel = item.item_type === "found" ? "Found" : "Lost";
      const imgSrc = item.image_url || FALLBACK_IMG;
      const btnText = item.item_type === "found" ? "Claim / Contact" : "I Found This";

      return `
        <div class="item-card">
          <img src="${imgSrc}" alt="${item.item_name}" onerror="this.src='${FALLBACK_IMG}'">
          <div class="item-info">
            <h3>${item.item_name}</h3>
            <p><i class="fa-solid fa-tag"></i> ${item.category}${item.colour ? " (" + item.colour + ")" : ""}</p>
            <p><i class="fa-solid fa-location-dot"></i> ${item.location}</p>
            <p><i class="fa-regular fa-calendar"></i> ${item.event_date}</p>
            <button type="button" class="claim-btn" onclick="openClaimModal(${item.id})">
              <i class="fa-solid fa-handshake"></i> ${btnText}
            </button>
          </div>
          <span class="status ${typeClass}">${typeLabel}</span>
        </div>
      `;
    }).join("");
  } catch (err) {
    noResults.textContent = "Unable to connect to backend server.";
    noResults.style.display = "block";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const urlParams = new URLSearchParams(window.location.search);
  const initialType = urlParams.get("type") || "";
  if (initialType) filterType.value = initialType;

  filterType.addEventListener("change", loadItems);
  filterSearch.addEventListener("input", loadItems);
  loadItems();
});
