from pydantic import BaseModel
from typing import Optional

class AuthUser(BaseModel):
    email: str
    password: str | None = None

class Candidate(BaseModel):
    name: str
    last_name: str
    status: str
    role: str
    time_experience: str
    compability: int
    job_vacancy_id: int
    saved: bool
    technical_skills: list[str]
    certifications: list[str]
    languages: list[str]
    specific_knowledges: list[str]
    location: str
    user_id: int
