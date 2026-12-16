
const complaintForm = document.getElementById("complaintForm");
const submitBtn = document.getElementById("submitBtn");

complaintForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    submitBtn.disabled = true;
    submitBtn.textContent = "Submitting...";

    const complaint = {
        name: document.getElementById("name").value.trim(),
        email: document.getElementById("email").value.trim(),
        location: document.getElementById("location").value.trim(),
        title: document.getElementById("title").value.trim(),
        description: document.getElementById("description").value.trim()
    };

    try {
        const response = await fetch("/api/complaints", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(complaint)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Complaint submission failed.");
        }

        document.getElementById("resultSection").classList.remove("hidden");

        document.getElementById("resultMessage").textContent =
            data.message;

        document.getElementById("complaintId").textContent =
            "Reference ID: CP-" + data.complaint_id;

        const aiResults = document.getElementById("aiResults");

        if (data.ai_analysis) {
            const ai = data.ai_analysis;

            aiResults.innerHTML = `
                <div class="ai-panel">
                    <h3>CityPulse AI Assessment</h3>
                    <p><strong>Category:</strong> ${escapeHTML(ai.category)}</p>
                    <p><strong>Severity:</strong> ${escapeHTML(ai.severity)}</p>
                    <p><strong>Priority:</strong> ${escapeHTML(ai.priority)}</p>
                    <p><strong>Analysis:</strong> ${escapeHTML(ai.analysis)}</p>
                    <p><strong>Recommended Action:</strong> ${escapeHTML(ai.recommended_action)}</p>
                    <p class="form-note">AI-generated suggestion. Human verification is required.</p>
                </div>
            `;
        } else {
            aiResults.textContent =
                "Your complaint was saved, but AI analysis is currently unavailable.";
        }

        complaintForm.reset();

        document.getElementById("resultSection").scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {
        alert(error.message);
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Submit Complaint →";
    }
});

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, function (character) {
        return {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        }[character];
    });
}
