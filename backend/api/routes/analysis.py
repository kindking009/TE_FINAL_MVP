from typing import List
from fastapi import APIRouter, Depends, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database import get_db
from backend.models.application import Application, ApplicationStatus
from backend.workflows.analyze_vacancy import analyze_vacancy_workflow
from backend.services.ranking import RankingService
from backend.api import schemas

router = APIRouter()

@router.post("/{vacancy_id}/start", status_code=status.HTTP_202_ACCEPTED)
async def start_analysis(vacancy_id: int, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    """Запуск фонового процесса анализа."""
    background_tasks.add_task(analyze_vacancy_workflow, db, vacancy_id)
    return {"message": "AI Analysis started."}

@router.get("/{vacancy_id}/results", response_model=List[schemas.Application])
async def get_results(vacancy_id: int, db: AsyncSession = Depends(get_db)):
    """Получение результатов с предзагрузкой всех связей."""
    query = (
        select(Application)
        .where(
            Application.vacancy_id == vacancy_id,
            Application.status.in_([ApplicationStatus.SHORTLISTED, ApplicationStatus.REJECTED])
        )
        .options(
            selectinload(Application.screening_result),
            selectinload(Application.candidate),
            selectinload(Application.vacancy) # Исправляет ошибку валидации схемы
        )
    )

    result = await db.execute(query)
    applications = result.scalars().all()

    if not applications:
        return []

    # Ранжирование по баллам ИИ
    return RankingService.rank_applications(applications)