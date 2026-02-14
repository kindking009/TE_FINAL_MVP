import asyncio
from sqlalchemy import delete
from backend.database import AsyncSessionLocal
from backend.models.application import Application
from backend.models.candidate import Candidate
from backend.models.screening_result import ScreeningResult

async def reset_database():
    """Полная очистка таблиц кандидатов и заявок для чистого теста импорта."""
    async with AsyncSessionLocal() as session:
        print("Cleaning up database tables...")
        # Порядок важен из-за внешних ключей (Foreign Keys)
        await session.execute(delete(ScreeningResult))
        await session.execute(delete(Application))
        await session.execute(delete(Candidate))

        await session.commit()
        print("Done! All candidates and applications have been removed.")

if __name__ == "__main__":
    asyncio.run(reset_database())