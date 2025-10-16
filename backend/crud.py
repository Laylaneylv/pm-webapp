from __future__ import annotations

from datetime import date, datetime
from typing import List

from fastapi import HTTPException
from sqlmodel import Session, select

from .data.process_data import PROCESS_DEFINITION
from .models import (
    Deliverable,
    DeliverableRead,
    DeliverableUpdate,
    Project,
    ProjectCreate,
    ProjectUpdate,
)


def create_project(session: Session, project_in: ProjectCreate) -> Project:
    project = Project.from_orm(project_in)
    session.add(project)
    session.commit()
    session.refresh(project)
    _create_deliverables_for_project(session, project.id)
    _update_project_progress(session, project.id)
    session.refresh(project)
    return project


def list_projects(session: Session) -> List[Project]:
    return session.exec(select(Project).order_by(Project.created_at)).all()


def get_project(session: Session, project_id: int) -> Project:
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


def update_project(
    session: Session, project_id: int, project_in: ProjectUpdate
) -> Project:
    project = get_project(session, project_id)
    project_data = project_in.dict(exclude_unset=True)
    for key, value in project_data.items():
        setattr(project, key, value)
    project.updated_at = datetime.utcnow()
    session.add(project)
    session.commit()
    session.refresh(project)
    return project


def list_deliverables(session: Session, project_id: int) -> List[Deliverable]:
    get_project(session, project_id)
    statement = (
        select(Deliverable)
        .where(Deliverable.project_id == project_id)
        .order_by(Deliverable.order_index)
    )
    return session.exec(statement).all()


def update_deliverable(
    session: Session, project_id: int, deliverable_id: int, data: DeliverableUpdate
) -> Deliverable:
    deliverable = session.get(Deliverable, deliverable_id)
    if not deliverable or deliverable.project_id != project_id:
        raise HTTPException(status_code=404, detail="Deliverable not found")
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(deliverable, key, value)
    session.add(deliverable)
    session.commit()
    session.refresh(deliverable)
    _update_project_progress(session, project_id)
    return deliverable


def seed_sample_projects(session: Session) -> None:
    existing = session.exec(select(Project.id).limit(1)).first()
    if existing:
        return

    samples: List[ProjectCreate] = [
        ProjectCreate(
            name="Solar Inverter Gen 5",
            category="Solar",
            current_gate="Gate 3",
            status="on-track",
            progress=75,
            next_milestone="System Acceptance Test completion",
            due_date=date(2025, 11, 15),
            owner="Sarah Chen",
            budget="$2.4M",
            team=12,
            is_sample=True,
        )
    ]

    for sample in samples:
        project = Project.from_orm(sample)
        session.add(project)
        session.commit()
        session.refresh(project)
        _create_deliverables_for_project(session, project.id)
        if sample.progress:
            _set_progress(session, project.id, sample.progress)
        session.refresh(project)


def serialize_deliverable(deliverable: Deliverable) -> DeliverableRead:
    return DeliverableRead.from_orm(deliverable)


def _create_deliverables_for_project(session: Session, project_id: int) -> None:
    order_index = 0
    for gate in PROCESS_DEFINITION.gates:
        for group in gate.deliverable_groups:
            for item in group.items:
                deliverable = Deliverable(
                    project_id=project_id,
                    gate_id=gate.id,
                    gate_name=gate.name,
                    group_title=group.title,
                    item=item,
                    order_index=order_index,
                )
                session.add(deliverable)
                order_index += 1
    session.commit()


def _update_project_progress(session: Session, project_id: int) -> None:
    statement = select(Deliverable).where(Deliverable.project_id == project_id)
    deliverables = session.exec(statement).all()
    if not deliverables:
        progress = 0
    else:
        total = len(deliverables)
        completed = sum(1 for d in deliverables if d.is_complete)
        progress = int((completed / total) * 100)
    project = session.get(Project, project_id)
    if project:
        project.progress = progress
        project.updated_at = datetime.utcnow()
        session.add(project)
        session.commit()


def _set_progress(session: Session, project_id: int, progress: int) -> None:
    statement = (
        select(Deliverable)
        .where(Deliverable.project_id == project_id)
        .order_by(Deliverable.order_index)
    )
    deliverables = session.exec(statement).all()
    total = len(deliverables)
    target_complete = int((progress / 100) * total) if total else 0
    for index, deliverable in enumerate(deliverables):
        deliverable.is_complete = index < target_complete
        session.add(deliverable)
    session.commit()
    _update_project_progress(session, project_id)
