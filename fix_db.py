# Создай файл fix_db.py в корне и запусти: python fix_db.py
import asyncio
from sqlalchemy import delete, update
from backend.database import AsyncSessionLocal
from backend.models.application import Application, ApplicationStatus
from backend.models.screening_result import ScreeningResult

async def fix():
    async with AsyncSessionLocal() as session:
        # Удаляем результаты с ошибками 404
        await session.execute(delete(ScreeningResult))
        # Возвращаем заявки в статус PENDING
        await session.execute(update(Application).values(status=ApplicationStatus.PENDING))
        await session.commit()
        print("База очищена. Можно запускать анализ!")

if __name__ == "__main__":
    asyncio.run(fix())