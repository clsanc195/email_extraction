"""Thin FastAPI layer over the email_workflow LangGraph package.

Owns serving concerns only: thread IDs, persistence (checkpointer),
interrupt/resume plumbing and HTTP shapes. The workflow itself lives in
email_workflow/ and can be lifted out without touching this file's concerns.
"""

import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from pydantic import BaseModel, Field

from email_workflow import build_workflow, get_case_types

app = FastAPI(title="Email Triage API", version="0.1.0")

# The UI is served separately (static file) — allow it to call us from anywhere.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Swap InMemorySaver for a durable checkpointer (Sqlite/Postgres) in production.
checkpointer = InMemorySaver()
workflow = build_workflow(checkpointer=checkpointer)


class EmailIn(BaseModel):
    email_text: str = Field(min_length=1)


class ReviewIn(BaseModel):
    case_type: str = Field(min_length=1)


def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def _snapshot_response(thread_id: str) -> dict:
    snapshot = workflow.get_state(_config(thread_id))
    if not snapshot.values:
        raise HTTPException(status_code=404, detail=f"Unknown thread_id '{thread_id}'")

    pending_interrupts = [i.value for task in snapshot.tasks for i in task.interrupts]
    status = "awaiting_human_review" if pending_interrupts else "completed"

    values = snapshot.values
    return {
        "thread_id": thread_id,
        "status": status,
        "interrupt": pending_interrupts[0] if pending_interrupts else None,
        "result": {
            "entities": values.get("entities"),
            "intent": values.get("intent"),
            "summary": values.get("summary"),
            "case_type": values.get("case_type"),
            "confidence": values.get("confidence"),
            "reasoning": values.get("reasoning"),
            "decided_by": values.get("decided_by"),
        },
    }


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/case-types")
def case_types() -> list[dict]:
    return get_case_types.invoke({})


@app.post("/emails")
def submit_email(body: EmailIn) -> dict:
    """Run the workflow on an email. Returns either the finished triage result
    or an awaiting_human_review payload with the thread_id needed to resume."""
    thread_id = uuid.uuid4().hex
    try:
        workflow.invoke({"email_text": body.email_text}, config=_config(thread_id))
    except Exception as exc:  # surface provider/config errors as HTTP 502
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return _snapshot_response(thread_id)


@app.get("/emails/{thread_id}")
def get_email(thread_id: str) -> dict:
    return _snapshot_response(thread_id)


@app.post("/emails/{thread_id}/review")
def resolve_review(thread_id: str, body: ReviewIn) -> dict:
    """Resume an interrupted workflow with the human-chosen case type."""
    snapshot = workflow.get_state(_config(thread_id))
    if not snapshot.values:
        raise HTTPException(status_code=404, detail=f"Unknown thread_id '{thread_id}'")
    if not any(task.interrupts for task in snapshot.tasks):
        raise HTTPException(status_code=409, detail="This thread is not awaiting human review")

    try:
        workflow.invoke(
            Command(resume={"case_type": body.case_type}),
            config=_config(thread_id),
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return _snapshot_response(thread_id)
