let currentItemsMap = {};

function ensureClaimModal() {
  if (document.getElementById("claimModal")) return;

  const modalHTML = `
    <div class="modal-overlay" id="claimModal">
      <div class="modal-box">
        <button class="modal-close" id="closeClaimModal" aria-label="Close">&times;</button>
        <h3 id="modalItemTitle" style="font-size:20px; margin-bottom:4px;">Claim Item</h3>
        <p id="modalItemMeta" style="font-size:12px; color:#5a7199;"></p>

        <div class="founder-card">
          <strong><i class="fa-solid fa-user-check"></i> Reported / Found By:</strong>
          <p id="founderName"></p>
          <p id="founderContactText"></p>
          <div class="founder-actions">
            <a id="founderCallBtn" href="#" class="btn-call"><i class="fa-solid fa-phone"></i> Call Now</a>
            <a id="founderEmailBtn" href="#" class="btn-mail"><i class="fa-solid fa-envelope"></i> Send Email</a>
          </div>
        </div>

        <form class="modal-form" id="claimSubmitForm">
          <input type="hidden" id="claimItemId">
          <input type="text" id="claimerName" placeholder="Your Full Name *" required>
          <input type="email" id="claimerEmail" placeholder="Your Email Address *" required>
          <input type="tel" id="claimerPhone" placeholder="Your Phone Number (Optional)">
          <textarea id="claimMessage" placeholder="Describe proof of ownership (e.g. phone wallpaper, unique mark, contents inside bag) *" required></textarea>
          <button type="submit" class="modal-submit">Confirm Claim & Move to History</button>
          <p id="claimStatusMsg" style="font-size:12px; text-align:center; margin-top:4px;"></p>
        </form>
      </div>
    </div>
  `;
  document.body.insertAdjacentHTML("beforeend", modalHTML);

  const modal = document.getElementById("claimModal");
  document.getElementById("closeClaimModal").addEventListener("click", () => modal.classList.remove("open"));
  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.classList.remove("open");
  });

  document.getElementById("claimSubmitForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const statusMsg = document.getElementById("claimStatusMsg");
    statusMsg.style.color = "#0878ec";
    statusMsg.textContent = "Submitting claim...";

    const payload = {
      item_id: document.getElementById("claimItemId").value,
      claimer_name: document.getElementById("claimerName").value.trim(),
      claimer_email: document.getElementById("claimerEmail").value.trim(),
      claimer_phone: document.getElementById("claimerPhone").value.trim(),
      message: document.getElementById("claimMessage").value.trim()
    };

    try {
      const res = await fetch("/api/claims", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      statusMsg.style.color = data.success ? "#07844a" : "#e13d55";
      statusMsg.textContent = data.message;

      if (data.success) {
        document.getElementById("claimSubmitForm").reset();
        if (typeof fetchRecentItems === "function") fetchRecentItems();
        if (typeof loadItems === "function") loadItems();
        setTimeout(() => {
          modal.classList.remove("open");
        }, 1200);
      }
    } catch (err) {
      statusMsg.style.color = "#e13d55";
      statusMsg.textContent = "Server error while submitting claim.";
    }
  });
}

function openClaimModal(itemId) {
  ensureClaimModal();
  const item = currentItemsMap[itemId];
  if (!item) return;

  document.getElementById("claimItemId").value = item.id;
  document.getElementById("modalItemTitle").textContent = item.item_name;
  document.getElementById("modalItemMeta").textContent =
    `${item.item_type.toUpperCase()} • ${item.category} • ${item.location} (${item.event_date})`;

  const rName = item.reporter_name || "FindIt Member";
  const rEmail = item.reporter_email || "shweetak878@gmail.com";
  const rPhone = item.reporter_phone || "+91 9654556312";

  document.getElementById("founderName").textContent = `Name: ${rName}`;
  document.getElementById("founderContactText").textContent = `Email: ${rEmail} | Phone: ${rPhone}`;
  document.getElementById("founderCallBtn").href = `tel:${rPhone}`;
  document.getElementById("founderEmailBtn").href =
    `mailto:${rEmail}?subject=${encodeURIComponent("Regarding " + item.item_name + " on FindIt")}`;

  document.getElementById("claimStatusMsg").textContent = "";
  document.getElementById("claimModal").classList.add("open");
}
