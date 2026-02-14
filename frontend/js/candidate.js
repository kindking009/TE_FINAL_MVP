/**
 * Candidate Detail Logic
 * Handles rendering AI insights and managing the final hiring decision.
 */

document.addEventListener('DOMContentLoaded', () => {
    const params = new URLSearchParams(window.location.search);
    const applicationId = params.get('id');

    if (!applicationId) {
        window.location.href = 'index.html';
        return;
    }

    // DOM Elements
    const mainContent = document.getElementById('mainContent');
    const loadingPlaceholder = document.getElementById('loadingPlaceholder');
    const candidateName = document.getElementById('candidateName');
    const candidateEmail = document.getElementById('candidateEmail');
    const reasoningText = document.getElementById('reasoningText');
    const missingSkillsList = document.getElementById('missingSkillsList');
    const redFlagsList = document.getElementById('redFlagsList');
    const bigScoreCircle = document.getElementById('bigScoreCircle');
    const techScore = document.getElementById('techScore');
    const softScore = document.getElementById('softScore');
    const statusBadgeContainer = document.getElementById('statusBadgeContainer');
    const feedbackSection = document.getElementById('feedbackSection');
    const feedbackContent = document.getElementById('feedbackContent');

    // Buttons
    const shortlistBtn = document.getElementById('shortlistBtn');
    const rejectBtn = document.getElementById('rejectBtn');
    const backBtn = document.getElementById('backToVacancy');

    // --- INITIALIZATION ---
    loadCandidateData();

    // --- EVENT LISTENERS ---

    backBtn.addEventListener('click', () => {
        // We need the vacancy ID to go back; we'll store it on the window object after load
        const vId = window.currentVacancyId;
        window.location.href = vId ? `vacancy.html?id=${vId}` : 'index.html';
    });

    shortlistBtn.addEventListener('click', () => {
        alert("Candidate has been moved to the Interview stage!");
        // In a full system, this would call an API to update status to 'shortlisted'
    });

    rejectBtn.addEventListener('click', async () => {
        if (!confirm("Are you sure you want to reject this candidate? This will generate AI feedback.")) return;

        rejectBtn.disabled = true;
        rejectBtn.innerText = "Processing...";

        try {
            const result = await api.rejectCandidate(applicationId);
            renderFeedback(result.feedback);
            loadCandidateData(); // Refresh status badge
        } catch (error) {
            alert("Rejection failed: " + error.message);
            rejectBtn.disabled = false;
            rejectBtn.innerText = "Reject Candidate";
        }
    });

    // --- FUNCTIONS ---

    async function loadCandidateData() {
        try {
            const app = await api.getApplicationDetails(applicationId);
            window.currentVacancyId = app.vacancy_id;

            renderInsights(app);

            loadingPlaceholder.style.display = 'none';
            mainContent.style.display = 'block';
        } catch (error) {
            console.error(error);
            loadingPlaceholder.innerHTML = `<h2>Error loading data.</h2>`;
        }
    }

    function renderInsights(app) {
        candidateName.innerText = `${app.candidate.first_name} ${app.candidate.last_name}`;
        candidateEmail.innerText = app.candidate.email;

        // Status Badge
        statusBadgeContainer.innerHTML = `<span class="badge badge-${app.status}">${app.status}</span>`;

        const res = app.screening_result;
        if (res) {
            reasoningText.innerText = res.reasoning;

            // Score handling
            bigScoreCircle.innerText = res.match_score;
            const scoreClass = res.match_score >= 70 ? 'score-high' : (res.match_score >= 40 ? 'score-mid' : 'score-low');
            bigScoreCircle.className = `score-circle ${scoreClass}`;

            techScore.innerText = `${res.technical_score}%`;
            softScore.innerText = `${res.soft_skills_score}%`;

            // Lists
            missingSkillsList.innerHTML = res.missing_skills.length
                ? res.missing_skills.map(s => `<li>${s}</li>`).join('')
                : '<li>None detected</li>';

            redFlagsList.innerHTML = res.red_flags.length
                ? res.red_flags.map(f => `<li>${f}</li>`).join('')
                : '<li>None detected</li>';

            // Show feedback if it already exists
            if (res.feedback) {
                renderFeedback(res.feedback);
            }
        }
    }

    function renderFeedback(text) {
        feedbackSection.style.display = 'block';
        feedbackContent.innerText = text;
        rejectBtn.style.display = 'none';
        shortlistBtn.style.display = 'none';
    }
});