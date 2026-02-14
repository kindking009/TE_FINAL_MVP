from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database import get_db
from backend.models.vacancy import Vacancy
from backend.api import schemas

router = APIRouter()

@router.post("/", response_model=schemas.Vacancy, status_code=status.HTTP_201_CREATED)
async def create_vacancy(
        vacancy_data: schemas.VacancyCreate,
        db: AsyncSession = Depends(get_db)
):
    """
    Create a new job vacancy.
    """
    new_vacancy = Vacancy(
        title=vacancy_data.title,
        description=vacancy_data.description,
        required_skills=vacancy_data.required_skills,
        is_active=vacancy_data.is_active
    )

    db.add(new_vacancy)
    await db.commit()
    await db.refresh(new_vacancy)

    return new_vacancy

@router.get("/", response_model=List[schemas.Vacancy])
async def read_vacancies(
        skip: int = 0,
        limit: int = 100,
        db: AsyncSession = Depends(get_db)
):
    """
    Retrieve all vacancies.
    """
    query = select(Vacancy).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{vacancy_id}", response_model=schemas.Vacancy)
async def read_vacancy(
        vacancy_id: int,
        db: AsyncSession = Depends(get_db)
):
    """
    Get a specific vacancy by ID.
    """
    query = select(Vacancy).where(Vacancy.id == vacancy_id)
    result = await db.execute(query)
    vacancy = result.scalar_one_or_none()

    if vacancy is None:
        raise HTTPException(status_code=404, detail="Vacancy not found")

    return vacancy