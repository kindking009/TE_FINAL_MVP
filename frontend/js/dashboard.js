/**
 * Dashboard Logic
 * Manages vacancy listing and the "Create Vacancy" modal workflow.
 */

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const vacancyList = document.getElementById('vacancyList');
    const openModalBtn = document.getElementById('openModalBtn');
    const closeModalBtn = document.getElementById('closeModalBtn');
    const vacancyModal = document.getElementById('vacancyModal');
    const modalOverlay = document.getElementById('modalOverlay');
    const createVacancyForm = document.getElementById('createVacancyForm');

    // --- INITIALIZATION ---
    loadVacancies();

    // --- EVENT LISTENERS ---

    // Modal Toggles
    openModalBtn.addEventListener('click', () => toggleModal(true));
    closeModalBtn.addEventListener('click', () => toggleModal(false));
    modalOverlay.addEventListener('click', () => toggleModal(false));

    // Form Submission
    createVacancyForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const formData = new FormData(createVacancyForm);
        const vacancyData = {
            title: formData.get('title'),
            description: formData.get('description'),
            required_skills: formData.get('required_skills'),
            is_active: true
        };

        try {
            await api.createVacancy(vacancyData);
            toggleModal(false);
            createVacancyForm.reset();
            loadVacancies(); // Refresh list
        } catch (error) {
            alert("Error creating vacancy: " + error.message);
        }
    });

    // --- FUNCTIONS ---

    async function loadVacancies() {
        try {
            const vacancies = await api.getVacancies();
            renderVacancies(vacancies);
        } catch (error) {
            vacancyList.innerHTML = `<p class="error">Failed to load vacancies.</p>`;
            console.error(error);
        }
    }

    function renderVacancies(vacancies) {
        if (vacancies.length === 0) {
            vacancyList.innerHTML = `<p>No active vacancies. Create one to get started.</p>`;
            return;
        }

        vacancyList.innerHTML = vacancies.map(v => `
            <div class="card vacancy-card">
                <div class="vacancy-info">
                    <h3>${v.title}</h3>
                    <p class="text-muted">${v.description.substring(0, 100)}...</p>
                    <div class="vacancy-meta">
                        <span class="badge ${v.is_active ? 'badge-shortlisted' : 'badge-rejected'}">
                            ${v.is_active ? 'Active' : 'Closed'}
                        </span>
                        <small>Created: ${new Date(v.created_at).toLocaleDateString()}</small>
                    </div>
                </div>
                <div class="vacancy-actions">
                    <a href="vacancy.html?id=${v.id}" class="btn btn-secondary">View Candidates</a>
                </div>
            </div>
        `).join('');
    }

    function toggleModal(show) {
        const display = show ? 'block' : 'none';
        vacancyModal.style.display = display;
        modalOverlay.style.display = display;
    }
});