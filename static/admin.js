
const API = "/api";

async function loadDashboard() {
    try {
        const [statsResponse, complaintsResponse] = await Promise.all([
            fetch(`${API}/dashboard`),
            fetch(`${API}/complaints`)
        ]);

        if (!statsResponse.ok || !complaintsResponse.ok) {
            throw new Error("Unable to load dashboard data.");
        }

        const stats = await statsResponse.json();
        const complaints = await complaintsResponse.json();

        document.getElementById("totalCount").textContent = stats.total;
        document.getElementById("pendingCount").textContent = stats.pending;
        document.getElementById("progressCount").textContent = stats.in_progress;
        document.getElementById("resolvedCount").textContent = stats.resolved;

        const table = document.getElementById("complaintTable");

        if (complaints.length === 0) {
            table.innerHTML = `
                <tr>
                    <td colspan="8">No complaints submitted yet.</td>
                </tr>
            `;
            return;
        }

        table.innerHTML = complaints.map(c => `
            <tr>
                <td>CP-${c.id}</td>
                <td>${escapeHTML(c.title)}</td>
                <td>${escapeHTML(c.location)}</td>
                <td>${escapeHTML(c.category)}</td>
                <td>${escapeHTML(c.severity)}</td>
                <td>${escapeHTML(c.priority)}</td>
                <td>
                    <select class="status-select"
                        onchange="updateStatus(${c.id}, this.value)">
                        ${["Submitted", "Under Review", "In Progress", "Resolved", "Rejected"]
                            .map(s => `
                                <option value="${s}" ${c.status === s ? "selected" : ""}>
                                    ${s}
                                </option>
                            `).join("")}
                    </select>
                </td>
                <td>
                    <button class="refresh-btn"
                        onclick="viewComplaint(${c.id})">
                        View
                    </button>
                </td>
            </tr>
        `).join("");

    } catch (error) {
        console.error(error);
        document.getElementById("complaintTable").innerHTML = `
            <tr><td colspan="8">Error loading complaints.</td></tr>
        `;
    }
}

async function updateStatus(id, status) {
    try {
        const response = await fetch(
            `${API}/complaints/${id}/status`,
            {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ status })
            }
        );

        if (!response.ok) {
            throw new Error("Status update failed.");
        }

        await loadDashboard();
        alert("Complaint status updated successfully.");

    } catch (error) {
        alert(error.message);
        loadDashboard();
    }
}

async function viewComplaint(id) {
    try {
        const response = await fetch(`${API}/complaints/${id}`);

        if (!response.ok) {
            throw new Error("Complaint not found.");
        }

        const c = await response.json();

        alert(
            `Complaint ID: CP-${c.id}\n\n` +
            `Name: ${c.name}\n` +
            `Email: ${c.email || "Not provided"}\n` +
            `Title: ${c.title}\n` +
            `Description: ${c.description}\n` +
            `Location: ${c.location}\n` +
            `AI Analysis: ${c.ai_analysis || "Unavailable"}\n` +
            `Status: ${c.status}`
        );

    } catch (error) {
        alert(error.message);
    }
}

async function generateReport() {
    const button = document.getElementById("reportBtn");
    const result = document.getElementById("reportResult");

    button.disabled = true;
    button.textContent = "Generating...";

    result.textContent = "Analyzing recorded complaints...";

    try {
        const response = await fetch(`${API}/ai-report`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Report generation failed.");
        }

        result.innerHTML = `
            <h3>City Overview</h3>
            <p>${escapeHTML(data.overview || data.report || "No overview available.")}</p>

            <h3>Major Issues</h3>
            ${makeList(data.major_issues)}

            <h3>Priority Areas</h3>
            ${makeList(data.priority_areas)}

            <h3>Recommendations</h3>
            ${makeList(data.recommendations)}
        `;

    } catch (error) {
        result.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Generate AI Report";
    }
}

function makeList(items) {
    if (!Array.isArray(items) || items.length === 0) {
        return "<p>No information available.</p>";
    }

    return `<ul>${items.map(item =>
        `<li>${escapeHTML(item)}</li>`
    ).join("")}</ul>`;
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

loadDashboard();
