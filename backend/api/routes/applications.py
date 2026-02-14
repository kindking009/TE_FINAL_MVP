from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database import get_db
from backend.models.application import Application, ApplicationStatus
from backend.models.candidate import Candidate
from backend.models.vacancy import Vacancy
from backend.utils.file_storage import FileStorage
from backend.services.demo_resume_importer import DemoResumeImporter
from backend.api import schemas

router = APIRouter()

@router.post("/", response_model=schemas.Application, status_code=status.HTTP_201_CREATED)
async def create_application(
        vacancy_id: int = Form(...),
        first_name: str = Form(...),
        last_name: str = Form(...),
        email: str = Form(...),
        phone: Optional[str] = Form(None),
        file: UploadFile = File(...),
        db: AsyncSession = Depends(get_db)
):
    """Создание новой заявки вручную."""
    vacancy = await db.get(Vacancy, vacancy_id)
    if not vacancy:
        raise HTTPException(status_code=404, detail="Vacancy not found")

    result = await db.execute(select(Candidate).where(Candidate.email == email))
    existing_candidate = result.scalars().first()

    if existing_candidate:
        app_check = await db.execute(
            select(Application).where(
                Application.candidate_id == existing_candidate.id,
                Application.vacancy_id == vacancy_id
            )
        )
        if app_check.scalars().first():
            raise HTTPException(status_code=400, detail="Already applied")

    file_path = await FileStorage.save_upload(file)

    if not existing_candidate:
        new_candidate = Candidate(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            resume_file_path=file_path
        )
        db.add(new_candidate)
        await db.commit()
        await db.refresh(new_candidate)
        candidate_id = new_candidate.id
    else:
        existing_candidate.resume_file_path = file_path
        candidate_id = existing_candidate.id

    new_application = Application(
        vacancy_id=vacancy_id,
        candidate_id=candidate_id,
        status=ApplicationStatus.PENDING
    )

    db.add(new_application)
    await db.commit()
    await db.refresh(new_application)
    return new_application

@router.get("/", response_model=List[schemas.Application])
async def get_applications(
        vacancy_id: Optional[int] = None,
        db: AsyncSession = Depends(get_db)
):
    """
    Получение списка заявок.
    Используем selectinload, чтобы избежать ошибки MissingGreenlet.
    """
    # Загружаем сразу кандидата, вакансию и результаты скрининга
    query = select(Application).options(
        selectinload(Application.candidate),
        selectinload(Application.vacancy),
        selectinload(Application.screening_result)
    )

    if vacancy_id:
        query = query.where(Application.vacancy_id == vacancy_id)

    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{application_id}", response_model=schemas.Application)
async def get_application(
        application_id: int,
        db: AsyncSession = Depends(get_db)
):
    """Получение одной заявки со всеми связями."""
    query = select(Application).where(Application.id == application_id).options(
        selectinload(Application.candidate),
        selectinload(Application.vacancy),
        selectinload(Application.screening_result)
    )
    result = await db.execute(query)
    application = result.scalars().first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return application

@router.post("/import-demo/{vacancy_id}")
async def import_demo_resumes(
        vacancy_id: int,
        db: AsyncSession = Depends(get_db)
):
    """Импорт демо-данных."""
    imported = await DemoResumeImporter.import_resumes(db, vacancy_id)
    return {
        "imported_count": len(imported),
        "files": imported
    }