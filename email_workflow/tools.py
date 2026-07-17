from langchain_core.tools import tool

# Replace or extend this catalog when porting the workflow. The node that
# classifies case types only depends on the tool's contract:
# a list of {"name": str, "description": str}.
_CASE_TYPES: list[dict] = [
    {
        "name": "billing_dispute",
        "description": "Questions or disagreements about charges, invoices, refunds or payments.",
    },
    {
        "name": "technical_issue",
        "description": "Product malfunctions, errors, outages or anything requiring technical support.",
    },
    {
        "name": "account_management",
        "description": "Account access, credential resets, profile changes, plan upgrades or cancellations.",
    },
    {
        "name": "shipping_delivery",
        "description": "Order status, delayed, lost or damaged shipments, and delivery address changes.",
    },
    {
        "name": "product_feedback",
        "description": "Praise, suggestions or general feedback about products and services with no action required.",
    },
    {
        "name": "general_inquiry",
        "description": "Questions about products, pricing or policies that do not fit any other category.",
    },
]


@tool
def get_case_types() -> list[dict]:
    """Return the catalog of valid case types, each with a name and description."""
    return _CASE_TYPES
