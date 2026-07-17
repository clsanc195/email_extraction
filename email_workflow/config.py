import os

# Model and threshold are env-driven so the package can be re-configured
# without code changes when ported into another app.
MODEL_NAME = os.getenv("EMAIL_WORKFLOW_MODEL", "claude-opus-4-8")
MAX_TOKENS = int(os.getenv("EMAIL_WORKFLOW_MAX_TOKENS", "4096"))

# If the LLM's confidence for a case type is below this, the workflow
# interrupts and waits for a human decision.
CONFIDENCE_THRESHOLD = float(os.getenv("EMAIL_WORKFLOW_CONFIDENCE_THRESHOLD", "0.75"))
