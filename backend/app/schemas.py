from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


TaskStatus = Literal["Not Started", "In Progress", "Completed", "Blocked"]
TaskPriority = Literal["Low", "Medium", "High"]


class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str | None = None
    assigned_to: str | None = None
    priority: TaskPriority = "Medium"
    due_date: date | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    assigned_to: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: date | None = None

    @model_validator(mode="after")
    def reject_null_required_updates(self):
        for field_name in ("title", "status", "priority"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    assigned_to: str | None
    status: str
    priority: str
    due_date: date | None

    model_config = ConfigDict(from_attributes=True)


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    owner: str = Field(min_length=1, max_length=100)
    start_date: date | None = None
    target_end_date: date | None = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str | None
    owner: str
    status: str
    start_date: date | None
    target_end_date: date | None

    model_config = ConfigDict(from_attributes=True)


class AIChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class AIChatResponse(BaseModel):
    project_id: int
    question: str
    answer: str
