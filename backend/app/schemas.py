from typing import Optional

from pydantic import BaseModel, Field, field_validator


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    email: str = Field(max_length=120)
    password: str = Field(min_length=8, max_length=72)

    @field_validator("name")
    @classmethod
    def clean_name(cls, v):
        v = " ".join(v.split())
        if any(c in v for c in "<>&\"'`"):
            raise ValueError("Name contains invalid characters")
        return v


class LoginIn(BaseModel):
    email: str = Field(max_length=120)
    password: str = Field(min_length=1, max_length=72)


class UrlScanIn(BaseModel):
    url: str = Field(min_length=1, max_length=4096)


class TextScanIn(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


class FeedbackIn(BaseModel):
    scan_id: Optional[int] = None
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    was_correct: Optional[bool] = None
    comment: Optional[str] = Field(default=None, max_length=1000)
