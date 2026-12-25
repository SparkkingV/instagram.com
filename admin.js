
const API_URL = "http://127.0.0.1:5000";

const form = document.getElementById("adminForm");
const message = document.getElementById("adminMessage");
const button = document.getElementById("adminButton");

form.addEventListener("submit", async (event) => {

    event.preventDefault();

    button.disabled = true;
    message.textContent = "Authenticating...";

    try {

        const response = await fetch(`${API_URL}/admin-login`, {
            method: "POST",
            credentials: "include",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                username: document.getElementById("adminUsername").value,
                password: document.getElementById("adminPassword").value
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error);
        }

        form.reset();
        window.location.href = "dashboard.html";

    } catch (error) {

        message.textContent = error.message;

    } finally {

        button.disabled = false;
    }
});
