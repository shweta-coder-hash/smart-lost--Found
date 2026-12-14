const photoInput = document.getElementById("itemPhoto");
const photoPreview = document.getElementById("photoPreview");
const reportForm = document.getElementById("reportForm");
const formMessage = document.getElementById("formMessage");

if (photoInput) {
  photoInput.addEventListener("change", function () {
    const file = this.files[0];
    if (!file) return;

    if (file.size > 5 * 1024 * 1024) {
      alert("Please choose an image smaller than 5MB.");
      this.value = "";
      photoPreview.style.display = "none";
      return;
    }

    photoPreview.src = URL.createObjectURL(file);
    photoPreview.style.display = "block";
  });
}

if (reportForm) {
  reportForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    const formData = new FormData(reportForm);
    formData.append("itemType", reportForm.dataset.itemType || "lost");

    formMessage.style.color = "#5035dc";
    formMessage.textContent = "Submitting report...";

    try {
      const res = await fetch("/api/items", {
        method: "POST",
        body: formData
      });
      const data = await res.json();
      if (data.success) {
        formMessage.style.color = "#07844a";
        formMessage.textContent = data.message + " Redirecting...";
        reportForm.reset();
        photoPreview.style.display = "none";
        setTimeout(() => { window.location.href = "../index.html"; }, 1200);
      } else {
        formMessage.style.color = "#e13d55";
        formMessage.textContent = data.message || "Failed to submit report.";
      }
    } catch (err) {
      formMessage.style.color = "#e13d55";
      formMessage.textContent = "Backend not reachable. Start Flask server (python backend/app.py).";
    }
  });
}
