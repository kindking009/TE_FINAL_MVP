/**
 * Vacancy Detail Logic
 * Управляет загрузкой файлов, запуском AI-анализа и рендерингом списка кандидатов.
 */

document.addEventListener('DOMContentLoaded', () => {
    const params = new URLSearchParams(window.location.search);
    const vacancyId = params.get('id');

    // Если ID вакансии отсутствует в URL, возвращаемся на главную
    if (!vacancyId) {
        window.location.href = 'index.html';
        return;
    }

    // --- ЭЛЕМЕНТЫ DOM ---
    const vacancyTitle = document.getElementById('vacancyTitle');
    const vacancyDesc = document.getElementById('vacancyDesc');
    const vacancySkills = document.getElementById('vacancySkills');
    const resumeUpload = document.getElementById('resumeUpload');
    const uploadBtn = document.getElementById('uploadBtn');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const importDemoBtn = document.getElementById('importDemoBtn');
    const uploadStatus = document.getElementById('uploadStatus');
    const candidateList = document.getElementById('candidateList');

    // --- ИНИЦИАЛИЗАЦИЯ ---
    loadVacancyData();
    loadCandidates();

    // --- ОБРАБОТЧИКИ СОБЫТИЙ ---

    /** 1. Ручная загрузка файлов (Step 1) */
    uploadBtn.addEventListener('click', async () => {
        const files = resumeUpload.files;
        if (files.length === 0) return alert("Please select files first.");

        uploadStatus.innerText = `Uploading ${files.length} files...`;
        uploadBtn.disabled = true;

        for (const file of files) {
            const formData = new FormData();
            formData.append('vacancy_id', vacancyId);
            formData.append('file', file);

            // Для MVP извлекаем имя из названия файла и ставим заглушку email
            const fileName = file.name.split('.')[0];
            formData.append('first_name', fileName);
            formData.append('last_name', 'Candidate');
            formData.append('email', `${fileName.toLowerCase().replace(/\s/g, '')}@example.com`);

            try {
                await api.uploadResume(formData);
            } catch (error) {
                console.error("Upload failed for", file.name, error);
            }
        }

        uploadStatus.innerText = "All uploads complete.";
        resumeUpload.value = '';
        uploadBtn.disabled = false;
        loadCandidates(); // Обновляем список после загрузки
    });

    /** 2. Импорт демо-данных из папки backend/data/resumes */
    importDemoBtn.addEventListener('click', async () => {
        try {
            importDemoBtn.disabled = true;
            importDemoBtn.innerText = "Importing...";

            const result = await api.importDemoResumes(vacancyId);

            uploadStatus.innerText = `Imported ${result.imported_count} demo resumes`;
            await loadCandidates();

            importDemoBtn.innerText = "Imported!";
            setTimeout(() => {
                importDemoBtn.innerText = "Import Applicants";
                importDemoBtn.disabled = false;
            }, 2000);

        } catch (error) {
            alert("Import failed: " + error.message);
            importDemoBtn.disabled = false;
            importDemoBtn.innerText = "Import Applicants";
        }
    });

    /** 3. Запуск AI-анализа (Step 2) */
    analyzeBtn.addEventListener('click', async () => {
        try {
            analyzeBtn.disabled = true;
            analyzeBtn.innerText = "AI is thinking...";
            await api.triggerAnalysis(vacancyId);

            // Опрос сервера каждые 3 секунды для обновления статусов
            let attempts = 0;
            const interval = setInterval(async () => {
                await loadCandidates();
                attempts++;
                // Останавливаем опрос через 5 попыток (15 сек)
                if (attempts > 5) {
                    clearInterval(interval);
                    analyzeBtn.disabled = false;
                    analyzeBtn.innerText = "Analyze with AI";
                }
            }, 3000);

        } catch (error) {
            alert("Analysis failed: " + error.message);
            analyzeBtn.disabled = false;
            analyzeBtn.innerText = "Analyze with AI";
        }
    });

    // --- ФУНКЦИИ ---

    /** Загрузка данных о вакансии (заголовок, описание, навыки) */
    async function loadVacancyData() {
        try {
            const v = await api.getVacancy(vacancyId);
            vacancyTitle.innerText = v.title;
            vacancyDesc.innerText = v.description;

            // Отрисовка бейджей с навыками
            vacancySkills.innerHTML = v.required_skills ? v.required_skills.split(',').map(s =>
                `<span class="badge badge-pending" style="margin-right:5px">${s.trim()}</span>`
            ).join('') : '';
        } catch (e) {
            console.error("Error loading vacancy:", e);
        }
    }

    /** Загрузка и объединение списка кандидатов */
    async function loadCandidates() {
        try {
            // Получаем все отклики
            const apps = await api.getApplicationsByVacancy(vacancyId);

            // Кнопка анализа активна, только если есть кандидаты со статусом 'pending'
            const hasPending = apps.some(a => a.status === 'pending');
            analyzeBtn.disabled = !hasPending || apps.length === 0;

            // Получаем результаты ранжирования (только обработанные AI)
            const rankedApps = await api.getAnalysisResults(vacancyId);

            // Объединяем: сначала отранжированные, затем те, что в очереди (pending)
            const displayList = [...rankedApps];
            apps.forEach(a => {
                if (!displayList.find(d => d.id === a.id)) displayList.push(a);
            });

            renderTable(displayList);
        } catch (e) {
            console.error("Error loading candidates:", e);
        }
    }

    /** Генерация HTML-таблицы кандидатов */
    function renderTable(apps) {
        if (apps.length === 0) {
            candidateList.innerHTML = '<tr><td colspan="5" class="text-center">No candidates yet.</td></tr>';
            return;
        }

        candidateList.innerHTML = apps.map(a => {
            // Извлекаем балл из результатов скрининга, если он есть
            const score = a.screening_result ? a.screening_result.match_score : null;

            // Определяем цвет кружка в зависимости от балла
            const scoreClass = score >= 70 ? 'score-high' : (score >= 40 ? 'score-mid' : 'score-low');

            return `
                <tr>
                    <td><strong>${a.candidate.first_name} ${a.candidate.last_name}</strong></td>
                    <td><span class="badge badge-${a.status}">${a.status}</span></td>
                    <td>
                        ${score !== null
                ? `<div class="score-circle ${scoreClass}">${score}</div>`
                : '<span class="text-muted">--</span>'
            }
                    </td>
                    <td>${new Date(a.applied_at).toLocaleDateString()}</td>
                    <td>
                        <a href="candidate.html?id=${a.id}" class="btn btn-secondary">Review</a>
                    </td>
                </tr>
            `;
        }).join('');
    }
});