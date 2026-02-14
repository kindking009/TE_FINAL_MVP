import asyncio
from sqlalchemy import delete
from backend.database import AsyncSessionLocal
from backend.models.application import Application, ApplicationStatus
from backend.models.screening_result import ScreeningResult

async def reset():
    async with AsyncSessionLocal() as session:
        print("Очистка результатов ошибок...")
        await session.execute(delete(ScreeningResult))
        # Возвращаем всех в очередь на анализ
        from sqlalchemy import update
        await session.execute(update(Application).values(status=ApplicationStatus.PENDING))
        await session.commit()
        print("База готова к чистому анализу!")

if __name__ == "__main__":
    asyncio.run(reset())