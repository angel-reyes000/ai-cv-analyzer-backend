from pydantic import BaseModel, Field
from typing import Optional

class AuthUser(BaseModel):
    email: str
    password: str | None = None

class Candidate(BaseModel):
    name: str
    last_name: str
    status: str = Field(description="Siempre usa 'new' y nada mas.")
    role: str
    time_experience: str = Field(description="Años y/o meses exactos, ejemplo: '1 año y 5 meses'")
    compability: int = Field(description="Nivel de campatibilidad entre la vacante y el candidato.", ge=0, le=100)
    job_vacancy_id: int
    saved: bool = Field(description="Siempre usa 'False'")
    experience: list[Experience]
    technical_skills: list[str]
    certifications: list[str]
    specific_knowledges: list[str]
    education: list[Education]
    languages: list[Languages]
    location: str
    contact: list[Contact]
    user_id: int

class Experience(BaseModel):
    title: str
    start_year: str = Field(description="Año y/o meses")
    end_year: str = Field(description="Año y/o meses")
    description: list[str]

class Education(BaseModel):
    title: str
    description: str

class Languages(BaseModel):
    language: str
    level: str

class Contact(BaseModel):
    type_contact: str
    data_contact: str

class UpdateCandidate(BaseModel):
    id: int
    status: str 
    saved: bool
    note: str | None = None