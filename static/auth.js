const signupForm = document.getElementById("signupForm");
const loginForm = document.getElementById("loginForm");

if (signupForm) {
    signupForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const username = document.getElementById("username").value;
        const email = document.getElementById("email").value;
        const role = document.getElementById("role").value;
        const password = document.getElementById("password").value;
        const confirmPassword = document.getElementById("confirmPassword").value;

        if (password !== confirmPassword) {
            alert("Passwords do not match!");
            return;
        }

        const response = await fetch("/api/signup", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                username: username,
                email: email,
                role: role,
                password: password
            })
        });

        const result = await response.json();

        if (response.ok) {
            alert(result.message);
            window.location.href = "/login";
        } else {
            const errorMsg = Array.isArray(result.detail)
                ? result.detail[0].msg
                : result.detail;
            alert(errorMsg);
        }
    });
}

if (loginForm) {
    loginForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;

        const response = await fetch("/api/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        const result = await response.json();

        if (response.ok) {
            localStorage.setItem("user", JSON.stringify(result.user));
            alert(result.message);
            window.location.href = "/dashboard";
        } else {
            const errorMsg = Array.isArray(result.detail)
                ? result.detail[0].msg
                : result.detail;
            alert(errorMsg);
        }
    });
}