# schemas/auth_schema.py
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class LoginRequest(BaseModel):
    username: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
    password: str = Field(..., min_length=8)
    