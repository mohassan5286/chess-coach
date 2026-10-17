import re
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, field_validator

Username = Annotated[str, StringConstraints(strip_whitespace=True, min_length=4, max_length=20)]

USERNAME_PATTERN = re.compile(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)?", re.IGNORECASE)


class SignupRequest(BaseModel):
    username: Username
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        if not USERNAME_PATTERN.fullmatch(value):
            raise ValueError(
                "Username must start with a letter, use only letters, digits, "
                "and at most one underscore (not at the start or end)"
            )
        if len(re.findall(r"[a-z]", value, re.IGNORECASE)) < 2:
            raise ValueError("Username must contain at least 2 letters")
        if len(re.findall(r"[0-9]", value)) < 2:
            raise ValueError("Username must contain at least 2 digits")

        return value
    