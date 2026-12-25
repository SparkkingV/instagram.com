
const API_URL = "http://127.0.0.1:5000";

const form = document.getElementById("simulationForm");
const message = document.getElementById("message");
const submitBtn = document.getElementById("submitBtn");

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const username = document
        .getElementById("username")
        .value.trim();

    const password = document
        .getElementById("password")
        .value;

    submitBtn.disabled = true;
    submitBtn.textContent = "Processing...";
    message.textContent = "";

    try {
        const response = await fetch(`${API_URL}/submit`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                username,
                password
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Submission failed");
        }

        form.reset();

window.location.href = "result.html";

    } catch (error) {
        message.style.color = "#ff7777";
        message.textContent = error.message;

    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Run Simulation";
    }
});
