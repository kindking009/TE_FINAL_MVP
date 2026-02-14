import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Импорт настроек и компонентов БД
from backend.config import settings
from backend.database import engine, Base
from backend.api.routes import vacancies, applications, analysis, feedback

# ==============================
# DATABASE LIFECYCLE
# ==============================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управляет жизненным циклом приложения.
    Автоматически создает таблицы в БД при запуске.
    """
    print("🚀 Starting AI-HR Screener application...")

    async with engine.begin() as conn:
        # Эта строка создает таблицы на основе моделей SQLAlchemy
        await conn.run_sync(Base.metadata.create_all)

    print("✅ Database ready and tables verified.")
    yield
    print("🛑 Shutting down application...")


# ==============================
# FASTAPI APP
# ==============================
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,  # Теперь это поле гарантированно есть в config.py
    lifespan=lifespan
)


# ==============================
# CORS (Frontend access)
# ==============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Для разработки оставляем все, для продакшена в КЗ лучше ограничить
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================
# ROUTERS
# ==============================
# Подключаем модули API с префиксами и тегами для Swagger документации
app.include_router(vacancies.router, prefix="/api/v1/vacancies", tags=["Vacancies"])
app.include_router(applications.router, prefix="/api/v1/applications", tags=["Applications"])
app.include_router(analysis.router, prefix="/api/v1/analysis", tags=["AI Analysis"])
app.include_router(feedback.router, prefix="/api/v1/feedback", tags=["Feedback"])


# ==============================
# ROOT ENDPOINT
# ==============================
@app.get("/")
async def root():
    """Информационный эндпоинт для проверки статуса API."""
    return {
        "status": "online",
        "message": "AI Resume Screening API is running",
        "docs": "/docs",
        "version": settings.VERSION
    }


# ==============================
# RUN SERVER
# ==============================
if __name__ == "__main__":
    # Запуск сервера через Python. reload=True важен для разработки
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)