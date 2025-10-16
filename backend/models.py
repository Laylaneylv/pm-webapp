from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class ProjectBase(SQLModel):
    name: str
    category: str
    current_gate: str
    status: str = "pending"
    progress: int = 0
    next_milestone: str
    due_date: date
    owner: str
    budget: str
    team: int
    is_sample: bool = False


class Project(ProjectBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(SQLModel):
    name: Optional[str] = None
    category: Optional[str] = None
    current_gate: Optional[str] = None
    status: Optional[str] = None
    progress: Optional[int] = None
    next_milestone: Optional[str] = None
    due_date: Optional[date] = None
    owner: Optional[str] = None
    budget: Optional[str] = None
    team: Optional[int] = None
    is_sample: Optional[bool] = None


class ProjectRead(ProjectBase):
    id: int
    created_at: datetime
    updated_at: datetime


class DeliverableBase(SQLModel):
    gate_id: str
    gate_name: str
    group_title: str
    item: str
    order_index: int
    is_complete: bool = False
    notes: Optional[str] = None


class Deliverable(DeliverableBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id", nullable=False)


class DeliverableRead(DeliverableBase):
    id: int
    project_id: int


class DeliverableUpdate(SQLModel):
    is_complete: Optional[bool] = None
    notes: Optional[str] = None


