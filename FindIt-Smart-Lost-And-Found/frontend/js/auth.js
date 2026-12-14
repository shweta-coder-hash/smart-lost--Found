const togglePassword = document.getElementById("togglePassword");
const passwordInput = document.getElementById("password");

if (togglePassword && passwordInput) {
  togglePassword.addEventListener("click", function () {
    if (passwordInput.type === "password") {
      passwordInput.type = "text";
      togglePassword.classList.replace("fa-eye", "fa-eye-slash");
    } else {
      passwordInput.type = "password";
      togglePassword.classList.replace("fa-eye-slash", "fa-eye");
    }
  });
}

const loginForm = document.getElementById("loginForm");
if (loginForm) {
  loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    const msg = document.getElementById("authMessage");
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });
      const data = await res.json();
      msg.style.color = data.success ? "#07844a" : "#e13d55";
      msg.textContent = data.message;
      if (data.success) {
        setTimeout(() => { window.location.href = "../index.html"; }, 800);
      }
    } catch (err) {
      msg.style.color = "#e13d55";
      msg.textContent = "Server error. Make sure Python Flask backend is running.";
    }
  });
}

const signupForm = document.getElementById("signupForm");
if (signupForm) {
  signupForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    const msg = document.getElementById("authMessage");
    const full_name = document.getElementById("fullName").value.trim();
    const email = document.getElementById("email").value.trim();
    const phone = document.getElementById("phone").value.trim();
    const password = document.getElementById("password").value;

    try {
      const res = await fetch("/api/auth/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ full_name, email, phone, password })
      });
      const data = await res.json();
      msg.style.color = data.success ? "#07844a" : "#e13d55";
      msg.textContent = data.message;
      if (data.success) {
        setTimeout(() => { window.location.href = "../index.html"; }, 800);
      }
    } catch (err) {
      msg.style.color = "#e13d55";
      msg.textContent = "Server error. Make sure Python Flask backend is running.";
    }
  });
}
