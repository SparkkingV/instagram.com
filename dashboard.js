
const API_URL = "sb_publishable_ZRGW4WVguAyFYj08Yt0UtA_uNbp6Cm8";

async function loadDashboard() {

    const body = document.getElementById("recordsBody");
    const message = document.getElementById("dashboardMessage");

    body.innerHTML = "<tr><td colspan='4'>Loading...</td></tr>";

    try {

        const response = await fetch(
    `${API_URL}/dashboard-data`,
    {
        credentials: "include"
    }
);

        if (!response.ok) {
            throw new Error("Unable to load dashboard");
        }

        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        const records = result.submissions || [];

        document.getElementById("totalSubmissions").textContent =
            result.total;

        document.getElementById("uniqueAccounts").textContent =
            new Set(records.map(item => item.test_username)).size;

        document.getElementById("recentRecords").textContent =
            records.length;

        body.replaceChildren();

        if (records.length === 0) {
            body.innerHTML =
                "<tr><td colspan='4'>No simulation records found.</td></tr>";
            return;
        }

        records.forEach(record => {

            const row = document.createElement("tr");

            const values = [
                record.id,
                record.test_username,
                record.password_length,
                new Date(record.submitted_at).toLocaleString()
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "";
                row.appendChild(cell);
            });

            body.appendChild(row);

        });

        message.textContent = "Dashboard updated successfully.";

        async function logout() {

    await fetch(`${API_URL}/admin-logout`, {
        method: "POST",
        credentials: "include"
    });

    window.location.href = "admin.html";
}

    } catch (error) {

        body.innerHTML =
            "<tr><td colspan='4'>Unable to load records.</td></tr>";

        message.textContent = error.message;
    }
}

loadDashboard();
