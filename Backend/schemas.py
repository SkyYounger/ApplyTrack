from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import date, datetime


class ApplicationCreate(BaseModel):
    company: str
    job_title: str
    status: str
    salary: str
    location: str
    date_applied: date | None = None
    job_link: str
    notes: str
    interview_date: date | None = None
    follow_up_date: date | None = None
    follow_up_completed: bool = False


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=15, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    is_active: bool
    model_config = ConfigDict(from_attributes=True)
