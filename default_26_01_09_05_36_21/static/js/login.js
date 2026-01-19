// Simple button loading effect (NO backend change)
document.getElementById("loginForm").addEventListener("submit", function () {
    const btn = document.querySelector(".login-btn");
    btn.innerHTML = "Logging in...";
    btn.disabled = true;
});
