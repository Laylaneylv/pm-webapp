from __future__ import annotations

import os
import sys
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List

import requests
import streamlit as st
from requests.exceptions import RequestException

if "__file__" in globals():
    ROOT_DIR = Path(__file__).resolve().parents[1]
    if str(ROOT_DIR) not in sys.path:
        sys.path.append(str(ROOT_DIR))

from backend.data.process_data import PROCESS_DEFINITION  # type: ignore  # noqa: E402

API_BASE = os.getenv("PROCESS_API_BASE", "http://localhost:8000")

SAMPLE_PROJECTS: List[Dict[str, Any]] = [
    {
        "id": 1,
        "name": "Solar Inverter Gen 5",
        "category": "Solar",
        "currentGate": "Gate 3",
        "status": "on-track",
        "progress": 75,
        "nextMilestone": "SAT Completion",
        "dueDate": "2025-11-15",
        "owner": "Sarah Chen",
        "budget": "$2.4M",
        "team": 12,
        "is_sample": True,
    }
]

STATUS_META = {
    "on-track": {"label": "On Track", "color": "#16a34a", "bg": "#dcfce7", "icon": "✅"},
    "at-risk": {"label": "At Risk", "color": "#b45309", "bg": "#fef3c7", "icon": "⚠️"},
    "delayed": {"label": "Delayed", "color": "#b91c1c", "bg": "#fee2e2", "icon": "⏱️"},
    "default": {"label": "Pending", "color": "#4b5563", "bg": "#e5e7eb", "icon": "•"},
}


@st.cache_data(show_spinner=False)
def fetch_json(path: str) -> Dict[str, Any]:
    url = f"{API_BASE}{path}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


@st.cache_data(show_spinner=False)
def fetch_projects_api(base_url: str) -> List[Dict[str, Any]]:
    response = requests.get(f"{base_url}/projects", timeout=10)
    response.raise_for_status()
    return response.json()


@st.cache_data(show_spinner=False)
def fetch_deliverables_api(base_url: str, project_id: int) -> List[Dict[str, Any]]:
    response = requests.get(f"{base_url}/projects/{project_id}/deliverables", timeout=10)
    response.raise_for_status()
    return response.json()


def create_project_api(base_url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    response = requests.post(f"{base_url}/projects", json=payload, timeout=10)
    response.raise_for_status()
    fetch_projects_api.clear()
    return response.json()


def update_deliverable_api(
    base_url: str, project_id: int, deliverable_id: int, payload: Dict[str, Any]
) -> Dict[str, Any]:
    response = requests.patch(
        f"{base_url}/projects/{project_id}/deliverables/{deliverable_id}",
        json=payload,
        timeout=10,
    )
    response.raise_for_status()
    fetch_projects_api.clear()
    fetch_deliverables_api.clear()
    return response.json()


def parse_budget(text: str) -> Decimal:
    stripped = text.replace("$", "").replace(",", "").strip().upper()
    if stripped.endswith("M"):
        return Decimal(stripped[:-1]) * Decimal("1000000")
    if stripped.endswith("K"):
        return Decimal(stripped[:-1]) * Decimal("1000")
    return Decimal(stripped or "0")


def ensure_session_defaults() -> None:
    if "custom_projects" not in st.session_state:
        st.session_state.custom_projects = []
    if "next_project_id" not in st.session_state:
        st.session_state.next_project_id = max(p["id"] for p in SAMPLE_PROJECTS) + 1
    if "selected_project" not in st.session_state:
        st.session_state.selected_project = None
    if "expanded_gate" not in st.session_state:
        st.session_state.expanded_gate = None
    if "show_project_form" not in st.session_state:
        st.session_state.show_project_form = False
    if "project_checklists" not in st.session_state:
        st.session_state.project_checklists = {}
    if "api_available" not in st.session_state:
        st.session_state.api_available = False


def toggle_gate(gate_id: str) -> None:
    if st.session_state.expanded_gate == gate_id:
        st.session_state.expanded_gate = None
    else:
        st.session_state.expanded_gate = gate_id


def ensure_checklist_for_project(project_id: int, process: Dict[str, Any]) -> None:
    checklists = st.session_state.project_checklists
    if project_id not in checklists:
        checklists[project_id] = {}
    for gate in process["gates"]:
        gate_entries = checklists[project_id].setdefault(gate["id"], {})
        for group in gate["deliverable_groups"]:
            for item in group["items"]:
                gate_entries.setdefault(item, False)


def update_custom_project_progress(project: Dict[str, Any]) -> None:
    if project.get("is_sample"):
        return
    checklist = st.session_state.project_checklists.get(project["id"], {})
    total_items = sum(len(items) for items in checklist.values())
    completed = sum(
        sum(1 for done in items.values() if done) for items in checklist.values()
    )
    project["progress"] = int((completed / total_items) * 100) if total_items else 0


def project_search_text(project: Dict[str, Any]) -> str:
    return " ".join(
        [
            project.get("name", ""),
            project.get("owner", ""),
            project.get("current_gate")
            or project.get("currentGate", ""),
        ]
    ).lower()


def load_projects(process: Dict[str, Any]) -> List[Dict[str, Any]]:
    try:
        projects = fetch_projects_api(API_BASE)
        st.session_state.api_available = True
        return projects
    except RequestException:
        st.session_state.api_available = False
        fallback = SAMPLE_PROJECTS + st.session_state.custom_projects
        for project in fallback:
            ensure_checklist_for_project(project["id"], process)
            update_custom_project_progress(project)
        return fallback


def handle_deliverable_toggle(project_id: int, deliverable_id: int) -> None:
    key = f"deliverable-{deliverable_id}"
    new_value = bool(st.session_state.get(key, False))
    try:
        update_deliverable_api(
            API_BASE, project_id, deliverable_id, {"is_complete": new_value}
        )
        st.rerun()
    except RequestException as exc:
        st.error(f"Failed to update deliverable status: {exc}")


def handle_notes_submission(project_id: int, deliverable: Dict[str, Any], notes: str) -> None:
    try:
        if notes != (deliverable.get("notes") or ""):
            update_deliverable_api(
                API_BASE, project_id, deliverable["id"], {"notes": notes}
            )
            st.success("Notes saved.")
            st.rerun()
        else:
            st.info("No changes detected for this deliverable.")
    except RequestException as exc:
        st.error(f"Failed to update deliverable: {exc}")


def render_header(process: Dict[str, Any]) -> None:
    col_left, col_right = st.columns([3, 1])
    with col_left:
        st.title("Energy Product Management")
        st.caption("General Energy Product Management Processor")
        st.write(process["description"])
        st.caption(process["applicability_note"])
    with col_right:
        governance = process["governance"]
        st.metric("Gate Voting Rule", "Super Majority")
        st.info(governance["voting_rule"])


def render_dashboard(projects: List[Dict[str, Any]], process: Dict[str, Any]) -> None:
    api_available = st.session_state.api_available
    if api_available:
        st.success(
            "Data is stored in the backend. Create a project to begin tracking your own gate deliverables."
        )
    else:
        st.warning(
            "Backend API is unreachable. Showing sample data with temporary in-memory tracking."
        )

    action_col1, action_col2 = st.columns([3, 1])
    with action_col1:
        search_term = st.text_input(
            "Search projects", placeholder="Search by name, owner, or gate"
        ).strip()

    with action_col2:
        create_label = (
            "Close Project Setup"
            if st.session_state.show_project_form
            else "Create New Project"
        )
        if st.button(create_label):
            st.session_state.show_project_form = not st.session_state.show_project_form

    if st.session_state.show_project_form:
        st.markdown("### Guided New Project Setup")
        with st.form("new_project"):
            name = st.text_input("Project name")
            category = st.text_input("Product category", value="Energy Storage")
            current_gate = st.selectbox(
                "Current gate", [gate["id"] for gate in process["gates"]]
            )
            status = st.selectbox(
                "Current status", ["on-track", "at-risk", "delayed", "pending"]
            )
            owner = st.text_input("Project owner")
            due_date = st.date_input("Target decision date")
            next_milestone = st.text_input(
                "Next milestone", value="Gate Deliverables Review"
            )
            budget = st.text_input("Budget request", value="$0.0M")
            team = st.number_input("Core team size", min_value=1, value=6)
            submitted = st.form_submit_button("Create project")

        if submitted:
            if not name or not owner:
                st.warning("Project name and owner are required.")
            else:
                if api_available:
                    payload = {
                        "name": name,
                        "category": category or "Energy",
                        "current_gate": current_gate,
                        "status": status,
                        "next_milestone": next_milestone,
                        "due_date": due_date.isoformat(),
                        "owner": owner,
                        "budget": budget or "$0.0M",
                        "team": int(team),
                        "is_sample": False,
                    }
                    try:
                        project = create_project_api(API_BASE, payload)
                        st.session_state.selected_project = project["id"]
                        st.session_state.show_project_form = False
                        st.success("Project created.")
                        st.rerun()
                    except RequestException as exc:
                        st.error(f"Failed to create project: {exc}")
                else:
                    project_id = st.session_state.next_project_id
                    st.session_state.next_project_id += 1
                    project = {
                        "id": project_id,
                        "name": name,
                        "category": category or "Energy",
                        "currentGate": current_gate,
                        "status": status,
                        "progress": 0,
                        "nextMilestone": next_milestone,
                        "dueDate": due_date.isoformat(),
                        "owner": owner,
                        "budget": budget or "$0.0M",
                        "team": int(team),
                        "is_sample": False,
                    }
                    ensure_checklist_for_project(project_id, process)
                    st.session_state.custom_projects.append(project)
                    st.session_state.selected_project = project_id
                    st.session_state.show_project_form = False
                    st.success(
                        "Project created. Use the checklist below to guide deliverables."
                    )
                    st.rerun()

    active = len(projects)
    on_track = sum(1 for p in projects if p["status"] == "on-track")
    at_risk = sum(1 for p in projects if p["status"] == "at-risk")
    total_budget = sum(parse_budget(p["budget"]) for p in projects)
    total_budget_m = total_budget / Decimal("1000000")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Active Projects", active)
    col2.metric("On Track", on_track)
    col3.metric("At Risk", at_risk)
    col4.metric("Total Budget", f"${total_budget_m:.1f}M")

    st.markdown("---")
    st.subheader("Active Projects")

    search_lower = search_term.lower()
    filtered = [project for project in projects if search_lower in project_search_text(project)]
    if not filtered:
        st.warning("No projects match the current search.")
        filtered = projects

    for project in filtered:
        current_gate = project.get("current_gate") or project.get("currentGate", "")
        next_milestone = project.get("next_milestone") or project.get(
            "nextMilestone", ""
        )
        due_date = project.get("due_date") or project.get("dueDate", "")
        progress = project.get("progress", 0)
        meta = STATUS_META.get(project.get("status", "default"), STATUS_META["default"])
        card = st.container()
        with card:
            sample_badge = ""
            if project.get("is_sample"):
                sample_badge = (
                    "<span style='margin-left:8px;font-size:0.75rem;color:#2563eb;'>Sample</span>"
                )
            st.write(
                f"### {project.get('name','')} "
                f"<span style='background:{meta['bg']};color:{meta['color']};"
                "padding:4px 10px;border-radius:999px;font-size:0.8rem;'>"
                f"{meta['icon']} {meta['label']}</span>"
                f"{sample_badge}",
                unsafe_allow_html=True,
            )
            stage_label = f"Stage: {current_gate}" if current_gate else ""
            st.caption(
                " • ".join(
                    filter(
                        None,
                        [
                            project.get("category", ""),
                            project.get("owner", ""),
                            stage_label,
                        ],
                    )
                )
            )

            progress_col, milestone_col = st.columns([2, 1])
            with progress_col:
                st.progress(progress / 100 if progress else 0.0)
                st.write(f"Progress: **{progress}%**")
            with milestone_col:
                st.write(f"Next milestone: **{next_milestone}**")
                st.write(f"Due: {due_date}")

            footer_col1, footer_col2, footer_col3 = st.columns(3)
            footer_col1.write(f"Budget: {project.get('budget','')}")
            footer_col2.write(f"Team Size: {project.get('team','')}")
            footer_col3.button(
                "Select Project",
                key=f"select-{project['id']}",
                on_click=lambda p=project["id"]: st.session_state.update(
                    {"selected_project": p}
                ),
            )

    if projects and st.session_state.selected_project is None:
        st.session_state.selected_project = projects[0]["id"]

    selected = next(
        (p for p in projects if p["id"] == st.session_state.selected_project), None
    )
    if selected:
        st.markdown("#### Guided Checklist")
        current_gate = selected.get("current_gate") or selected.get("currentGate", "")
        st.write(
            f"Focus on **{current_gate}** deliverables. Mark items as complete and capture reflections as you prepare."
        )
        if api_available:
            render_project_guidance_api(selected, process)
        else:
            render_project_guidance_offline(selected, process)


def render_project_guidance_offline(
    project: Dict[str, Any], process: Dict[str, Any]
) -> None:
    project_id = project["id"]
    ensure_checklist_for_project(project_id, process)
    checklist = st.session_state.project_checklists[project_id]
    disable_inputs = project.get("is_sample", False)

    for gate in process["gates"]:
        gate_id = gate["id"]
        is_current = gate_id == (project.get("currentGate") or project.get("current_gate"))
        gate_key = gate_id.replace(" ", "_")
        with st.expander(gate["name"], expanded=is_current):
            st.write(f"**Focus:** {gate['focus']}")
            st.caption(gate["evaluation"])
            completed = 0
            total = 0
            for group_index, group in enumerate(gate["deliverable_groups"]):
                st.markdown(f"**{group['title']}**")
                for item_index, item in enumerate(group["items"]):
                    total += 1
                    key = f"chk-{project_id}-{gate_key}-{group_index}-{item_index}"
                    checked = st.checkbox(
                        item,
                        value=checklist[gate_id][item],
                        key=key,
                        disabled=disable_inputs,
                    )
                    if not disable_inputs:
                        checklist[gate_id][item] = checked
                    completed += int(checked)
            if total:
                st.progress(completed / total)
                st.write(f"{completed}/{total} deliverables prepared.")
            if is_current and completed == total and not disable_inputs:
                st.success(
                    "All deliverables completed for this gate. Schedule the review and advance the project when stakeholders approve."
                )


def render_project_guidance_api(project: Dict[str, Any], process: Dict[str, Any]) -> None:
    try:
        deliverables = fetch_deliverables_api(API_BASE, project["id"])
    except RequestException as exc:
        st.error(f"Unable to load deliverables from API: {exc}")
        render_project_guidance_offline(project, process)
        return

    by_gate: Dict[str, List[Dict[str, Any]]] = {}
    for deliverable in deliverables:
        by_gate.setdefault(deliverable["gate_id"], []).append(deliverable)

    for gate in process["gates"]:
        gate_id = gate["id"]
        gate_deliverables = by_gate.get(gate_id, [])
        is_current = gate_id == project.get("current_gate")
        with st.expander(gate["name"], expanded=is_current):
            st.write(f"**Focus:** {gate['focus']}")
            st.caption(gate["evaluation"])
            if not gate_deliverables:
                st.info("Deliverables not yet initialized for this gate.")
                continue

            total = len(gate_deliverables)
            completed = sum(1 for item in gate_deliverables if item["is_complete"])
            st.progress(completed / total if total else 0.0)
            st.write(f"{completed}/{total} deliverables prepared.")

            grouped: Dict[str, List[Dict[str, Any]]] = {}
            for item in gate_deliverables:
                grouped.setdefault(item["group_title"], []).append(item)

            for group_title, items in grouped.items():
                st.markdown(f"**{group_title}**")
                for deliverable in items:
                    checkbox_key = f"deliverable-{deliverable['id']}"
                    st.session_state.setdefault(
                        checkbox_key, deliverable["is_complete"]
                    )
                    if st.session_state[checkbox_key] != deliverable["is_complete"]:
                        st.session_state[checkbox_key] = deliverable["is_complete"]
                    st.checkbox(
                        deliverable["item"],
                        key=checkbox_key,
                        value=deliverable["is_complete"],
                        on_change=handle_deliverable_toggle,
                        args=(project["id"], deliverable["id"]),
                    )
                    notes_default = deliverable.get("notes") or ""
                    with st.form(f"deliverable-form-{deliverable['id']}"):
                        notes_input = st.text_area(
                            "Notes",
                            value=notes_default,
                            key=f"notes-field-{deliverable['id']}",
                        )
                        submitted = st.form_submit_button("Save deliverable updates")
                        if submitted:
                            handle_notes_submission(
                                project["id"], deliverable, notes_input
                            )


def render_gates(process: Dict[str, Any]) -> None:
    st.subheader("Stage Gates & Technical Reviews")
    st.write(
        "Navigate the gated development model. Expand a gate to review focus areas and key deliverables."
    )
    for gate in process["gates"]:
        expanded = st.session_state.expanded_gate == gate["id"]
        with st.expander(gate["name"], expanded=expanded):
            st.write(f"**Focus:** {gate['focus']}")
            st.write(f"**Evaluation:** {gate['evaluation']}")
            for group in gate["deliverable_groups"]:
                st.markdown(f"**{group['title']}**")
                for item in group["items"]:
                    st.markdown(f"- {item}")
            st.button(
                "Toggle Focus",
                key=f"gate-{gate['id']}",
                on_click=toggle_gate,
                args=(gate["id"],),
            )

    st.markdown("---")
    st.subheader("Gate Disposition Guidelines")
    for disposition in process["governance"]["dispositions"]:
        st.write(f"**{disposition['name']}** — {disposition['definition']}")


def render_documents(process: Dict[str, Any]) -> None:
    st.subheader("HLPRD Templates & Documents")
    search = st.text_input(
        "Search documents", placeholder="Search templates or playbooks"
    ).lower()

    docs = [
        {
            "title": "HLPRD Template",
            "description": "High-Level Product Requirements Document covering problem to metrics.",
            "tag": "Template",
        },
        {
            "title": "Gate Review Checklist",
            "description": "Comprehensive readiness questions for each gate.",
            "tag": "Checklist",
        },
        {
            "title": "Risk Register Template",
            "description": "Log for risk likelihood, impact, and mitigation owners.",
            "tag": "Template",
        },
        {
            "title": "Test Plan Templates",
            "description": "Hardware, software, SAT, and certification validation plans.",
            "tag": "Protocol",
        },
        {
            "title": "Go/No-Go Decision Framework",
            "description": "Scoring rubric supporting executive launch decisions.",
            "tag": "Framework",
        },
    ]

    filtered = [
        doc
        for doc in docs
        if search in doc["title"].lower() or search in doc["description"].lower()
    ]
    if not filtered:
        st.info("No documents match the current search. Showing all entries.")
        filtered = docs

    for doc in filtered:
        st.write(
            f"**{doc['title']}** — {doc['description']} "
            f"*(Category: {doc['tag']})*"
        )

    st.markdown("---")
    st.subheader("HLPRD Core Sections")
    for idx, section in enumerate(process["hlprd_sections"], start=1):
        st.write(f"{idx}. **{section['section']}** — {section['description']}")
        st.caption(section["focus_examples"])


def render_team(process: Dict[str, Any]) -> None:
    st.subheader("RACI Matrix")
    st.write("Roles and responsibilities across gate activities.")
    st.dataframe(process["raci_matrix"], use_container_width=True)
    st.caption("Legend: A = Accountable, R = Responsible, C = Consulted, I = Informed")

    st.markdown("---")
    st.subheader("Best Practices")
    for practice in process["best_practices"]:
        st.markdown(f"**{practice['theme']}**")
        for item in practice["practices"]:
            st.markdown(f"- {item}")


def main() -> None:
    st.set_page_config(page_title="Energy Product Management Process", layout="wide")
    ensure_session_defaults()

    with st.spinner("Loading process definition..."):
        try:
            process = fetch_json("/process")
        except RequestException:
            st.error(
                f"Unable to reach API at {API_BASE}. "
                "Confirm the FastAPI backend is running. Using bundled data instead."
            )
            process = asdict(PROCESS_DEFINITION)

    render_header(process)

    projects = load_projects(process)
    if projects and st.session_state.selected_project is None:
        st.session_state.selected_project = projects[0]["id"]

    tab_dashboard, tab_gates, tab_documents, tab_team = st.tabs(
        ["Dashboard", "Gates", "Documents", "Team"]
    )

    with tab_dashboard:
        render_dashboard(projects, process)

    with tab_gates:
        render_gates(process)

    with tab_documents:
        render_documents(process)

    with tab_team:
        render_team(process)

    doc = process["document_control"]
    st.markdown("---")
    st.caption(
        f"Document Control • Version {doc['version']} • Review Cycle: {doc['review_cycle']} • Owner: {doc['owner']}"
    )
    if doc.get("effective_date"):
        st.caption(f"Effective Date: {doc['effective_date']}")


if __name__ == "__main__":
    main()
