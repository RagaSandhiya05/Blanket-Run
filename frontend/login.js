/* BLANKET RUN - LOGIN PAGE INTERACTIONS */

document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("login-form");
    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");
    const togglePassword = document.getElementById("toggle-password");
    const loginMessage = document.getElementById("login-message");

    // Redirect users who already have a demo session.
    if (sessionStorage.getItem("blanketRunDemoAuthenticated") === "true") {
        window.location.replace("index.html");
        return;
    }

    // Show or hide password.
    if (togglePassword && passwordInput) {
        togglePassword.addEventListener("click", () => {
            const isPassword = passwordInput.type === "password";

            passwordInput.type = isPassword ? "text" : "password";
            togglePassword.textContent = isPassword ? "Hide" : "Show";
        });
    }

    // Handle demo login form.
    if (loginForm) {
        loginForm.addEventListener("submit", (event) => {
            event.preventDefault();

            const email = emailInput.value.trim();
            const password = passwordInput.value;

            loginMessage.textContent = "";
            loginMessage.style.color = "#ff8585";

            if (!email || !password) {
                loginMessage.textContent =
                    "Please enter both your email and password.";
                return;
            }

            const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            if (!emailPattern.test(email)) {
                loginMessage.textContent =
                    "Please enter a valid email address.";
                return;
            }

            if (password.length < 8) {
                loginMessage.textContent =
                    "Password must contain at least 8 characters.";
                return;
            }

            // DEMO ONLY: This is not real authentication.
            sessionStorage.setItem("blanketRunDemoAuthenticated", "true");

            loginMessage.style.color = "#20c9b0";
            loginMessage.textContent = "Login successful! Redirecting...";

            window.setTimeout(() => {
                window.location.replace("index.html");
            }, 600);
        });
    }
});
