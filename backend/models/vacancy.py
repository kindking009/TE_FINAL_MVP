from datetime import datetime
from typing import List, Optional

from sqlalchemy import String, Text, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base

class Vacancy(Base):
    """
    Represents a Job Opening (Vacancy).
    HR creates this to define what they are looking for.
    """
    __tablename__ = "vacancies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # We store skills as a simple text block or comma-separated string for this MVP
    required_skills: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationship: A Vacancy has many Applications
    # We use a string reference "Application" to avoid circular imports
    applications: Mapped[List["Application"]] = relationship(
        "Application",
        back_populates="vacancy",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Vacancy(id={self.id}, title='{self.title}')>"