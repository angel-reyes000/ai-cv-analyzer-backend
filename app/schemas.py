from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional

# Las longitudes y obligatorios reflejan app/database/001_tables.sql.
# Si cambias una columna, actualiza tambien app/validations.ts en el frontend.

def clip(value, max_length: int):
    """Recorta los textos generados por el LLM al tamaño de su columna VARCHAR."""
    if isinstance(value, str):
        return value.strip()[:max_length]
    return value

class AuthUser(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    email: str = Field(min_length=1, max_length=50)  # users.email VARCHAR(50)
    password: str | None = Field(default=None, max_length=72)  # limite de bcrypt

class Candidate(BaseModel):
    name: str
    last_name: str
    status: str = Field(description="Siempre usa 'new' y nada mas.")
    role: str
    time_experience: str = Field(description="Años y/o meses exactos de experiencia, ejemplo: '1 año y 5 meses'")
    compability: int = Field(description="Nivel de campatibilidad entre la vacante y el candidato.", ge=0, le=100)
    job_vacancy_id: int | None = None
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

    # candidates: name/last_name/role VARCHAR(50), status VARCHAR(20), location VARCHAR(100)
    @field_validator("name", "last_name", "role", mode="before")
    @classmethod
    def clip_50(cls, value):
        return clip(value, 50)

    @field_validator("status", mode="before")
    @classmethod
    def clip_20(cls, value):
        return clip(value, 20)

    @field_validator("location", mode="before")
    @classmethod
    def clip_100(cls, value):
        return clip(value, 100)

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
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int = Field(gt=0)
    status: str = Field(min_length=1, max_length=20)  # candidates.status VARCHAR(20) NOT NULL
    saved: bool
    note: str | None = None  # candidates.note TEXT

class JobVacancy(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=50)
    area: str = Field(min_length=1, max_length=50)
    work_arrangement: str = Field(min_length=1, max_length=50)
    location: str = Field(min_length=1, max_length=100)
    minimum_experience: str = Field(min_length=1, max_length=30)
    education_level: str = Field(min_length=1, max_length=30)
    required_skills: str = Field(min_length=1)
    lenguages: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1)

class UpdateJobVacancy(JobVacancy):
    id: int = Field(gt=0)
