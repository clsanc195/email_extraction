# Email Triage Workflow

A self-contained LangGraph workflow that triages inbound emails — entity
extraction, intent classification, summarization, and case-type assignment
with a human-in-the-loop fallback — served by a thin FastAPI layer, with a
detachable static HTML UI.

## The graph (as compiled today)

```mermaid
flowchart TD
    START([__start__]) --> A["analyze_email\nextract typed entities · classify intent · summarize"]
    A --> C["classify_case_type\ninvoke get_case_types tool · LLM assigns type + confidence"]
    C -- "confidence ≥ 0.75" --> E([__end__])
    C -. "confidence < 0.75\n(or off-catalog answer)" .-> H["human_review\ninterrupt() — run pauses"]
    H -- "resume with {case_type}" --> E

    style H fill:#fff3cd,stroke:#d97706,color:#111
    style A fill:#f2f0ff,color:#111
    style C fill:#f2f0ff,color:#111
```

*(Structure generated from `build_workflow().get_graph().draw_mermaid()` and
annotated — dashed edge = conditional route into the interrupt.)*

1. **analyze_email** — one structured-output LLM call returns `EmailAnalysis`:
   - `entities` — typed against a **closed taxonomy** (`EntityType` literal:
     person, organization, product, order_id, tracking_number, account_id,
     invoice_id, date, duration, email, phone, amount, location, other).
     Multiple entities of the same type are preserved as separate entries.
   - `intent` — exactly one of `complaint | appreciation | neutral`
   - `summary` — 1–3 sentences
2. **classify_case_type** — invokes the `@tool`-decorated `get_case_types`
   catalog, then a structured-output call returns `CaseTypeDecision`
   (`case_type`, `confidence 0–1`, `reasoning`). An off-catalog answer is
   forced to confidence 0.
3. **Routing** — confidence ≥ `EMAIL_WORKFLOW_CONFIDENCE_THRESHOLD`
   (default `0.75`) ends the run with `decided_by: "llm"`; otherwise
   **human_review** raises a LangGraph `interrupt` carrying the catalog and
   the model's suggestion, and the run pauses until resumed with a human
   choice (`decided_by: "human"`, confidence 1.0).

All LLM output is typed end-to-end: both calls use
`with_structured_output(...)` with Pydantic models, so nodes receive
validated objects — never raw JSON strings.

## Layout

| Path | Role | Coupling |
|---|---|---|
| `email_workflow/` | The workflow (state, schemas, nodes, tools, graph factory) | Depends only on langgraph / langchain-anthropic / pydantic. **Portable — copy this directory to move the workflow.** |
| `api/` | FastAPI layer: thread IDs, checkpointer, interrupt/resume over HTTP | Depends on `email_workflow`; replaceable |
| `ui/index.html` | Static demo UI, talks to the API via fetch | Zero build step; API base URL editable in-page |
| `sample_emails.md` | 22 test emails: 3 per case type + 4 ambiguous ones that exercise human review | — |

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
export ANTHROPIC_API_KEY=<your real key>   # the placeholder from .env.example will 401
./.venv/bin/uvicorn api.main:app --reload --port 8000
```

Sanity-check the key a shell actually has:

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://api.anthropic.com/v1/models \
  -H "x-api-key: $ANTHROPIC_API_KEY" -H "anthropic-version: 2023-06-01"   # 200 = valid
```

Open the UI (no build, no server required):

```bash
open ui/index.html
# or serve it: python3 -m http.server 3000 --directory ui
```

## API

| Method | Path | Description |
|---|---|---|
| `POST` | `/emails` | `{"email_text": "..."}` → triage result, or `awaiting_human_review` + interrupt payload |
| `GET` | `/emails/{thread_id}` | Current state of a run |
| `POST` | `/emails/{thread_id}/review` | `{"case_type": "..."}` → resumes an interrupted run |
| `GET` | `/case-types` | The case type catalog (from the `get_case_types` tool) |
| `GET` | `/health` | Liveness |

```bash
curl -s localhost:8000/emails -H 'content-type: application/json' \
  -d '{"email_text": "I was charged twice for order #4521 and I want a refund now."}'

# if status == awaiting_human_review:
curl -s localhost:8000/emails/<thread_id>/review -H 'content-type: application/json' \
  -d '{"case_type": "billing_dispute"}'
```

## Porting the workflow elsewhere

1. Copy `email_workflow/` into the target app.
2. Install `langgraph`, `langchain-anthropic`, `pydantic`.
3. Compile it with whatever persistence the host app uses:

```python
from email_workflow import build_workflow
from langgraph.types import Command

graph = build_workflow(checkpointer=your_checkpointer)
config = {"configurable": {"thread_id": "some-id"}}

result = graph.invoke({"email_text": "..."}, config=config)
# if interrupted, later:
graph.invoke(Command(resume={"case_type": "billing_dispute"}), config=config)
```

Customization points:

- **Case types** — edit `email_workflow/tools.py`, or replace `get_case_types`
  with one backed by your datastore; the classifier only relies on it
  returning `[{"name": ..., "description": ...}]`.
- **Entity taxonomy** — extend the `EntityType` literal in
  `email_workflow/schemas.py` (single source of truth; state and validation
  follow automatically).
- **Env config** — `EMAIL_WORKFLOW_MODEL` (default `claude-opus-4-8`),
  `EMAIL_WORKFLOW_CONFIDENCE_THRESHOLD` (default `0.75`),
  `EMAIL_WORKFLOW_MAX_TOKENS` (default `4096`).
