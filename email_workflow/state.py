from typing import Literal, Optional

from typing_extensions import TypedDict

from email_workflow.schemas import EntityType


class Entity(TypedDict):
    type: EntityType
    value: str


class EmailState(TypedDict, total=False):
    # input
    email_text: str

    # analysis
    entities: list[Entity]
    intent: Literal["complaint", "appreciation", "neutral"]
    summary: str

    # case type classification
    case_types: list[dict]           # [{"name": ..., "description": ...}]
    case_type: Optional[str]
    confidence: float
    reasoning: str
    decided_by: Literal["llm", "human"]
