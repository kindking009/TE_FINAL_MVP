import os
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.models.candidate import Candidate
from backend.models.application import Application, ApplicationStatus

class DemoResumeImporter:
    @staticmethod
    async def import_resumes(db: AsyncSession, vacancy_id: int):
        # Определяем путь к папке с резюме
        demo_dir = Path("data/resumes").absolute()
        print(f"\n[DEBUG] Searching for PDF files in: {demo_dir}")

        if not demo_dir.exists():
            print(f"[DEBUG] ERROR: Directory {demo_dir} does not exist!")
            return []

        # Находим все PDF (поддерживаем разные расширения)
        pdf_files = list(demo_dir.glob("*.pdf")) + list(demo_dir.glob("*.PDF"))
        print(f"[DEBUG] Found {len(pdf_files)} PDF files.")

        imported_apps = []

        for file_path in pdf_files:
            # Создаем уникальный email на базе имени файла
            email = f"demo_{file_path.stem.lower().replace(' ', '_')}@test.com"

            # Поиск кандидата (используем .first() вместо .scalar_one_or_none())
            candidate_query = await db.execute(select(Candidate).where(Candidate.email == email))
            existing_candidate = candidate_query.scalars().first()

            if not existing_candidate:
                candidate = Candidate(
                    first_name=file_path.stem.split('_')[0],
                    last_name="Demo",
                    email=email,
                    resume_file_path=str(file_path)
                )
                db.add(candidate)
                await db.flush() # Получаем ID без коммита всей транзакции
                candidate_id = candidate.id
                print(f"[DEBUG] Created new candidate: {email}")
            else:
                candidate_id = existing_candidate.id
                print(f"[DEBUG] Candidate already exists: {email}")

            # Проверка существующей заявки (используем .first() для защиты от дублей)
            app_query = await db.execute(
                select(Application).where(
                    Application.candidate_id == candidate_id,
                    Application.vacancy_id == vacancy_id
                )
            )

            if app_query.scalars().first():
                print(f"[DEBUG] Application already exists for {email}, skipping.")
                continue

            # Создание новой заявки
            new_app = Application(
                vacancy_id=vacancy_id,
                candidate_id=candidate_id,
                status=ApplicationStatus.PENDING
            )
            db.add(new_app)
            imported_apps.append(file_path.name)

        # Сохраняем все изменения одним махом
        await db.commit()
        print(f"[DEBUG] Successfully processed. New imports: {len(imported_apps)}\n")
        return imported_apps