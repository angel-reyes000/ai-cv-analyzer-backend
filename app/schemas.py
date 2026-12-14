from pydantic import BaseModel
from typing import Optional

class AuthUser(BaseModel):
    email: str
    password: str | None = None
