from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field

# --- VACANCY SCHEMAS ---

class VacancyBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10)
    required_skills: Optional[str] = None
    is_active: bool = True

class VacancyCreate(VacancyBase):
    pass

class Vacancy(VacancyBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- CANDIDATE SCHEMAS ---

class CandidateBase(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    resume_file_path: str

class CandidateCreate(CandidateBase):
    # When creating, we might not have extracted text yet
    pass

class Candidate(CandidateBase):
    id: int
    resume_text: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- SCREENING RESULT SCHEMAS ---

class ScreeningResultBase(BaseModel):
    match_score: int = Field(..., ge=0, le=100)
    technical_score: int = Field(..., ge=0, le=100)
    soft_skills_score: int = Field(..., ge=0, le=100)
    reasoning: str
    missing_skills: List[str] = []
    red_flags: List[str] = []
    feedback: Optional[str] = None

class ScreeningResultCreate(ScreeningResultBase):
    application_id: int

class ScreeningResult(ScreeningResultBase):
    id: int
    analyzed_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- APPLICATION SCHEMAS ---

class ApplicationBase(BaseModel):
    vacancy_id: int
    candidate_id: int
    status: str

class ApplicationCreate(ApplicationBase):
    pass

class Application(ApplicationBase):
    id: int
    applied_at: datetime

    # Nested objects for response structure
    vacancy: Optional[Vacancy] = None
    candidate: Optional[Candidate] = None
    screening_result: Optional[ScreeningResult] = None

    model_config = ConfigDict(from_attributes=True)

# --- GENERIC RESPONSE SCHEMAS ---

class AIAnalysisRequest(BaseModel):
    vacancy_id: int
    candidate_ids: List[int]