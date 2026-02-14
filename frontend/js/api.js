/**
 * API Communication Layer
 * Централизованный слой для взаимодействия с FastAPI Backend.
 */

const API_BASE_URL = "http://localhost:8000/api/v1";

const api = {
    // --- VACANCIES (ВАКАНСИИ) ---

    /** Получить список всех активных вакансий */
    async getVacancies() {
        const response = await fetch(`${API_BASE_URL}/vacancies/`);
        if (!response.ok) throw new Error("Failed to fetch vacancies");
        return await response.json();
    },

    /** Создать новую вакансию */
    async createVacancy(vacancyData) {
        const response = await fetch(`${API_BASE_URL}/vacancies/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(vacancyData),
        });
        if (!response.ok) throw new Error("Failed to create vacancy");
        return await response.json();
    },

    /** Получить детали конкретной вакансии по ID */
    async getVacancy(id) {
        const response = await fetch(`${API_BASE_URL}/vacancies/${id}`);
        if (!response.ok) throw new Error("Vacancy not found");
        return await response.json();
    },

    // --- APPLICATIONS & RESUMES (ОТКЛИКИ И РЕЗЮМЕ) ---

    /** Загрузить PDF-резюме вручную через FormData */
    async uploadResume(formData) {
        // Браузер автоматически установит Content-Type: multipart/form-data
        const response = await fetch(`${API_BASE_URL}/applications/`, {
            method: "POST",
            body: formData,
        });
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || "Failed to upload resume");
        }
        return await response.json();
    },

    /** Получить список всех откликов для конкретной вакансии */
    async getApplicationsByVacancy(vacancyId) {
        const response = await fetch(`${API_BASE_URL}/applications/?vacancy_id=${vacancyId}`);
        if (!response.ok) throw new Error("Failed to fetch applications");
        return await response.json();
    },

    /** Получить полную информацию об одном отклике (включая кандидата) */
    async getApplicationDetails(applicationId) {
        const response = await fetch(`${API_BASE_URL}/applications/${applicationId}`);
        if (!response.ok) throw new Error("Failed to fetch application details");
        return await response.json();
    },

    // --- AI ANALYSIS (ИИ-АНАЛИЗ) ---

    /** Запустить процесс фонового анализа всех новых резюме для вакансии */
    async triggerAnalysis(vacancyId) {
        const response = await fetch(`${API_BASE_URL}/analysis/${vacancyId}/start`, {
            method: "POST",
        });
        if (!response.ok) throw new Error("Failed to start AI analysis");
        return await response.json();
    },

    /** Получить отранжированные результаты анализа (Shortlisted/Rejected) */
    async getAnalysisResults(vacancyId) {
        const response = await fetch(`${API_BASE_URL}/analysis/${vacancyId}/results`);
        if (!response.ok) throw new Error("Failed to fetch analysis results");
        return await response.json();
    },

    // --- DECISIONS & FEEDBACK (РЕШЕНИЯ) ---

    /** Отклонить кандидата и (опционально) отправить фидбек */
    async rejectCandidate(applicationId) {
        const response = await fetch(`${API_BASE_URL}/feedback/${applicationId}/reject`, {
            method: "POST",
        });
        if (!response.ok) throw new Error("Failed to process rejection");
        return await response.json();
    },

    // --- DEMO IMPORT (ИМПОРТ ДЕМО-ДАННЫХ) ---

    /** Автоматически создать кандидатов из PDF-файлов в папке data/resumes */
    async importDemoResumes(vacancyId) {
        const response = await fetch(`${API_BASE_URL}/applications/import-demo/${vacancyId}`, {
            method: "POST"
        });
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || "Failed to import demo resumes");
        }
        return await response.json();
    }
};