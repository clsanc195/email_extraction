"""Pydantic schemas used for structured LLM output."""

from typing import Literal

from pydantic import BaseModel, Field

# Closed entity taxonomy. Extend deliberately — a catch-all invites noise.
EntityType = Literal[
    "person",
    "organization",
    "product",
    "order_id",
    "tracking_number",
    "account_id",
    "invoice_id",
    "date",
    "duration",
    "email",
    "phone",
    "amount",
    "location",
    "other",
]


class ExtractedEntity(BaseModel):
    type: EntityType = Field(description="Entity type from the allowed taxonomy")
    value: str = Field(description="The entity text exactly as it appears in the email")


class EmailAnalysis(BaseModel):
    """Entities, intent and summary extracted from a single email."""

    entities: list[ExtractedEntity] = Field(description="All notable entities found in the email")
    intent: Literal["complaint", "appreciation", "neutral"] = Field(
        description="Overall intent of the email sender"
    )
    summary: str = Field(description="Concise 1-3 sentence summary of the email")


class CaseTypeDecision(BaseModel):
    """The case type the email should be filed under."""

    case_type: str = Field(description="Name of the chosen case type; must be one of the provided valid case types")
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="Your confidence in this assignment between 0.0 and 1.0",
    )
    reasoning: str = Field(description="Short justification for the choice and confidence")
