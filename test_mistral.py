import asyncio
from sqlalchemy import update, delete
from backend.database import AsyncSessionLocal
from backend.models.application import Application, ApplicationStatus
from backend.models.screening_result import ScreeningResult

async def reset_database():
    print("🧹 Очистка старых результатов анализа...")
    async with AsyncSessionLocal() as session:
        # 1. Удаляем все старые результаты с нулями
        await session.execute(delete(ScreeningResult))

        # 2. Возвращаем заявки в статус ожидания (PENDING)
        await session.execute(
            update(Application).values(status=ApplicationStatus.PENDING)
        )

        await session.commit()
    print("✅ База готова. Теперь ИИ проанализирует всех кандидатов заново!")

if __name__ == "__main__":
    asyncio.run(reset_database())