import json
from functools import lru_cache

from langchain_anthropic import ChatAnthropic
from langgraph.graph import END
from langgraph.types import interrupt

from email_workflow.config import CONFIDENCE_THRESHOLD, MAX_TOKENS, MODEL_NAME
from email_workflow.schemas import CaseTypeDecision, EmailAnalysis
from email_workflow.state import EmailState
from email_workflow.tools import get_case_types


@lru_cache(maxsize=1)
def _llm() -> ChatAnthropic:
    # Lazy so the package can be imported (and the graph compiled) without
    # credentials, e.g. in tests or when rendering the graph diagram.
    return ChatAnthropic(model=MODEL_NAME, max_tokens=MAX_TOKENS)


def analyze_email(state: EmailState) -> dict:
    """Extract entities, classify intent and summarize the email."""
    analysis: EmailAnalysis = _llm().with_structured_output(EmailAnalysis).invoke(
        [
            (
                "system",
                "You analyze inbound customer emails. Extract entities a support "
                "agent would act on (people, identifiers, amounts, dates, contact "
                "details, products); skip generic object or document mentions that "
                "carry no actionable value. Use 'other' only when an entity is "
                "clearly actionable but fits no listed type. Classify the sender's "
                "intent as exactly one of complaint, appreciation or neutral, and "
                "write a concise summary.",
            ),
            ("user", state["email_text"]),
        ]
    )
    return {
        "entities": [e.model_dump() for e in analysis.entities],
        "intent": analysis.intent,
        "summary": analysis.summary,
    }


def classify_case_type(state: EmailState) -> dict:
    """Fetch the case type catalog via the tool and let the LLM assign one."""
    case_types = get_case_types.invoke({})
    valid_names = {ct["name"] for ct in case_types}

    decision: CaseTypeDecision = _llm().with_structured_output(CaseTypeDecision).invoke(
        [
            (
                "system",
                "You assign customer emails to a case type. Choose exactly one case "
                "type from the provided catalog. Report an honest confidence between "
                "0.0 and 1.0 — do not inflate it. If the email fits several types or "
                "none well, that must be reflected as low confidence.\n\n"
                f"Valid case types:\n{json.dumps(case_types, indent=2)}",
            ),
            (
                "user",
                f"Email summary: {state['summary']}\n"
                f"Sender intent: {state['intent']}\n\n"
                f"Full email:\n{state['email_text']}",
            ),
        ]
    )

    # An invalid name means the model went off-catalog: force human review.
    confidence = decision.confidence if decision.case_type in valid_names else 0.0

    return {
        "case_types": case_types,
        "case_type": decision.case_type if decision.case_type in valid_names else None,
        "confidence": confidence,
        "reasoning": decision.reasoning,
        "decided_by": "llm",
    }


def route_after_classification(state: EmailState) -> str:
    if state.get("confidence", 0.0) >= CONFIDENCE_THRESHOLD:
        return END
    return "human_review"


def human_review(state: EmailState) -> dict:
    """Interrupt the graph and wait for a human to pick the case type.

    The resume payload must be: {"case_type": "<one of the valid names>"}.
    """
    resume = interrupt(
        {
            "reason": "low_confidence_case_type",
            "message": "The model was not confident enough to assign a case type. "
                       "Please choose one.",
            "email_summary": state.get("summary"),
            "intent": state.get("intent"),
            "llm_suggestion": {
                "case_type": state.get("case_type"),
                "confidence": state.get("confidence"),
                "reasoning": state.get("reasoning"),
            },
            "case_types": state.get("case_types", []),
        }
    )

    chosen = resume["case_type"] if isinstance(resume, dict) else str(resume)
    valid_names = {ct["name"] for ct in state.get("case_types", [])}
    if valid_names and chosen not in valid_names:
        raise ValueError(f"'{chosen}' is not a valid case type: {sorted(valid_names)}")

    return {
        "case_type": chosen,
        "confidence": 1.0,
        "decided_by": "human",
        "reasoning": "Assigned by human reviewer.",
    }
