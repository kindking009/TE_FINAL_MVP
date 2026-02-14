from datetime import datetime
from typing import List, Optional

from sqlalchemy import ForeignKey, Integer, Text, JSON, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base

class ScreeningResult(Base):
    """
    Stores the AI analysis output for a specific application.
    This contains the structured data returned by Gemini.
    """
    __tablename__ = "screening_results"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Связь "один к одному" с таблицей applications
    application_id: Mapped[int] = mapped_column(
        ForeignKey("applications.id"),
        unique=True,
        nullable=False
    )

    # AI Scoring (0-100)
    match_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    technical_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    soft_skills_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Detailed Reasoning
    reasoning: Mapped[str] = mapped_column(Text, nullable=False)

    # Structured lists stored as JSON (PostgreSQL/SQLite support)
    missing_skills: Mapped[List[str]] = mapped_column(JSON, default=list)
    red_flags: Mapped[List[str]] = mapped_column(JSON, default=list)

    # Generated feedback for the candidate (useful for automated rejection emails)
    feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    analyzed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Relationship back to the application
    # Убедитесь, что в Application.py указано back_populates="screening_result"
    application: Mapped["Application"] = relationship(
        "Application",
        back_populates="screening_result"
    )

    def __repr__(self) -> str:
        return f"<ScreeningResult(id={self.id}, application_id={self.application_id}, score={self.match_score})>"