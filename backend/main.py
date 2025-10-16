from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any, Dict, List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session

from .data.process_data import PROCESS_DEFINITION
from .crud import (
    create_project,
    get_project,
    list_deliverables,
    list_projects,
    seed_sample_projects,
    serialize_deliverable,
    update_deliverable,
    update_project,
)
from .database import create_db_and_tables, get_session, engine
from .models import DeliverableRead, DeliverableUpdate, ProjectCreate, ProjectRead, ProjectUpdate


def _serialize(item: Any) -> Any:
    """Recursively convert dataclasses into plain dicts/lists."""
    if is_dataclass(item):
        return {key: _serialize(value) for key, value in asdict(item).items()}
    if isinstance(item, list):
        return [_serialize(value) for value in item]
    if isinstance(item, dict):
        return {key: _serialize(value) for key, value in item.items()}
    return item


app = FastAPI(
    title="Energy Product Management Process API",
    description="API for retrieving the gated product management process definition.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    create_db_and_tables()
    with Session(engine) as session:
        seed_sample_projects(session)


@app.get("/process")
def get_process() -> Dict[str, Any]:
    return _serialize(PROCESS_DEFINITION)


@app.get("/process/gates")
def list_gates() -> Dict[str, Any]:
    process = _serialize(PROCESS_DEFINITION)
    return {"gates": process["gates"]}


@app.get("/process/gates/{gate_id}")
def get_gate(gate_id: str) -> Dict[str, Any]:
    gate = next(
        (gate for gate in PROCESS_DEFINITION.gates if gate.id.lower() == gate_id.lower()),
        None,
    )
    if not gate:
        raise HTTPException(status_code=404, detail=f"Gate '{gate_id}' not found.")
    return _serialize(gate)


@app.get("/process/hlprd")
def list_hlprd_sections() -> Dict[str, Any]:
    return {"hlprd": _serialize(PROCESS_DEFINITION.hlprd_sections)}


@app.get("/process/assessment-framework")
def list_assessment_framework() -> Dict[str, Any]:
    return {"assessment_framework": _serialize(PROCESS_DEFINITION.assessment_framework)}


@app.get("/process/best-practices")
def list_best_practices() -> Dict[str, Any]:
    return {"best_practices": _serialize(PROCESS_DEFINITION.best_practices)}


@app.get("/process/raci")
def list_raci_entries() -> Dict[str, Any]:
    return {"raci": _serialize(PROCESS_DEFINITION.raci_matrix)}


@app.get("/projects", response_model=List[ProjectRead])
def api_list_projects(session: Session = Depends(get_session)) -> List[ProjectRead]:
    projects = list_projects(session)
    return [ProjectRead.from_orm(project) for project in projects]


@app.post("/projects", response_model=ProjectRead, status_code=201)
def api_create_project(
    payload: ProjectCreate, session: Session = Depends(get_session)
) -> ProjectRead:
    payload.progress = 0
    payload.is_sample = payload.is_sample or False
    project = create_project(session, payload)
    return ProjectRead.from_orm(project)


@app.get("/projects/{project_id}", response_model=ProjectRead)
def api_get_project(project_id: int, session: Session = Depends(get_session)) -> ProjectRead:
    project = get_project(session, project_id)
    return ProjectRead.from_orm(project)


@app.patch("/projects/{project_id}", response_model=ProjectRead)
def api_update_project(
    project_id: int, payload: ProjectUpdate, session: Session = Depends(get_session)
) -> ProjectRead:
    project = update_project(session, project_id, payload)
    return ProjectRead.from_orm(project)


@app.get("/projects/{project_id}/deliverables", response_model=List[DeliverableRead])
def api_list_deliverables(
    project_id: int, session: Session = Depends(get_session)
) -> List[DeliverableRead]:
    deliverables = list_deliverables(session, project_id)
    return [serialize_deliverable(deliverable) for deliverable in deliverables]


@app.patch(
    "/projects/{project_id}/deliverables/{deliverable_id}",
    response_model=DeliverableRead,
)
def api_update_deliverable(
    project_id: int,
    deliverable_id: int,
    payload: DeliverableUpdate,
    session: Session = Depends(get_session),
) -> DeliverableRead:
    deliverable = update_deliverable(session, project_id, deliverable_id, payload)
    return serialize_deliverable(deliverable)


@app.get("/health")
def healthcheck() -> Dict[str, str]:
    return {"status": "ok"}
