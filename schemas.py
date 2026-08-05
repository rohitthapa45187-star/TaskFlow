from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, Literal


class UserCreate(BaseModel):
    name: str
    email: str


class UserResponse(UserCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ProjectCreate(BaseModel):
    name: str
    owner_id: int


class ProjectResponse(ProjectCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)

    description: Optional[str] = None

    priority: Literal["low", "medium", "high"]

    status: str = "pending"

    due_date: Optional[str] = None

    project_id: int

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Title cannot be empty")

        return value


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[Literal["low", "medium", "high"]] = None
    status: Optional[str] = None
    due_date: Optional[str] = None


class TaskResponse(TaskBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class QuickAddRequest(BaseModel):
    description: str
    project_id: int