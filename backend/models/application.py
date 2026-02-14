from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import ForeignKey, DateTime, Enum as SQLEnum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base

# We do not import Vacancy or Candidate directly here to avoid circular imports at module level
# SQLAlchemy handles string-based references perfectly

class ApplicationStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SHORTLISTED = "shortlisted"
    REJECTED = "rejected"

class Application(Base):
    """
    Represents the link between a Candidate and a Vacancy.
    Tracks the lifecycle of the application (Applied -> Processing -> Result).
    """
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    vacancy_id: Mapped[int] = mapped_column(ForeignKey("vacancies.id"), nullable=False)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidates.id"), nullable=False)

    status: Mapped[ApplicationStatus] = mapped_column(
        SQLEnum(ApplicationStatus),
        default=ApplicationStatus.PENDING,
        nullable=False
    )

    applied_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    vacancy: Mapped["Vacancy"] = relationship("Vacancy", back_populates="applications")
    candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="applications")

    # One-to-One relationship with the AI analysis result
    screening_result: Mapped[Optional["ScreeningResult"]] = relationship(
        "ScreeningResult",
        back_populates="application",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Application(id={self.id}, status='{self.status}')>"