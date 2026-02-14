from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database import get_db
from backend.models.application import Application, ApplicationStatus
# ЗАМЕНЕНО: Больше никакого Gemini
from backend.ai.mistral_client import MistralAIClient

router = APIRouter()

@router.post("/{application_id}/reject", status_code=status.HTTP_200_OK)
async def reject_candidate(application_id: int, db: AsyncSession = Depends(get_db)):
    """Отказ кандидату с генерацией письма через Mistral AI."""

    # Загружаем заявку со всеми связями
    query = (
        select(Application)
        .where(Application.id == application_id)
        .options(
            selectinload(Application.candidate),
            selectinload(Application.vacancy),
            selectinload(Application.screening_result)
        )
    )

    result = await db.execute(query)
    application = result.scalar_one_or_none()

    if not application or not application.screening_result:
        raise HTTPException(status_code=404, detail="Application result not found")

    # Переключаемся на Mistral
    ai_client = MistralAIClient()

    candidate_name = f"{application.candidate.first_name} {application.candidate.last_name}"

    # Генерируем текст письма
    feedback_text = await ai_client.generate_feedback(
        candidate_name=candidate_name,
        vacancy_title=application.vacancy.title,
        reasoning=application.screening_result.reasoning
    )

    # Сохраняем статус и фидбек
    application.status = ApplicationStatus.REJECTED
    application.screening_result.feedback = feedback_text

    await db.commit()
    return {"status": "rejected", "feedback": feedback_text}