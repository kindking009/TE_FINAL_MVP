import logging
from typing import List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.models.vacancy import Vacancy
from backend.models.application import Application, ApplicationStatus
from backend.models.screening_result import ScreeningResult
from backend.services.pdf_parser import PDFParser
from backend.services.anonymizer import Anonymizer
from backend.ai.mistral_client import MistralAIClient # ПОДКЛЮЧЕНО: Mistral

logger = logging.getLogger(__name__)

async def analyze_vacancy_workflow(session: AsyncSession, vacancy_id: int) -> List[int]:
    """Оркестратор скрининга через Mistral AI."""

    # 1. Загрузка вакансии
    result = await session.execute(select(Vacancy).where(Vacancy.id == vacancy_id))
    vacancy = result.scalar_one_or_none()
    if not vacancy:
        logger.error(f"Vacancy {vacancy_id} not found.")
        return []

    # 2. Загрузка заявок с кандидатами
    query = (
        select(Application)
        .where(Application.vacancy_id == vacancy_id, Application.status == ApplicationStatus.PENDING)
        .options(selectinload(Application.candidate))
    )
    result = await session.execute(query)
    applications = result.scalars().all()

    if not applications:
        return []

    ai_client = MistralAIClient()
    processed_ids = []

    # 3. Цикл анализа
    for app in applications:
        try:
            app.status = ApplicationStatus.PROCESSING
            await session.commit()

            # А. Парсинг и Б. Анонимизация
            raw_text = PDFParser.extract_text(app.candidate.resume_file_path)
            app.candidate.resume_text = raw_text
            anonymized_text = Anonymizer.anonymize(raw_text)

            # В. Анализ через Mistral
            ai_result = await ai_client.analyze_candidate(
                vacancy_title=vacancy.title,
                vacancy_desc=vacancy.description,
                candidate_text=anonymized_text
            )

            # Г. Сохранение результата
            screening = ScreeningResult(
                application_id=app.id,
                match_score=ai_result.get("match_score", 0),
                technical_score=ai_result.get("technical_score", 0),
                soft_skills_score=ai_result.get("soft_skills_score", 0),
                reasoning=ai_result.get("reasoning", "No info"),
                missing_skills=ai_result.get("missing_skills", []),
                red_flags=ai_result.get("red_flags", [])
            )
            session.add(screening)
            app.status = ApplicationStatus.SHORTLISTED
            await session.commit()
            processed_ids.append(app.id)

        except Exception as e:
            logger.error(f"Error in application {app.id}: {str(e)}")
            app.status = ApplicationStatus.PENDING
            await session.commit()

    return processed_ids