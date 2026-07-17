"""Self-contained email triage workflow built on LangGraph.

This package has no knowledge of FastAPI or any serving layer. To port it,
copy this directory and depend on: langgraph, langchain-anthropic, pydantic.

Usage:
    from email_workflow import build_workflow

    graph = build_workflow(checkpointer=my_checkpointer)
    result = graph.invoke({"email_text": "..."}, config={"configurable": {"thread_id": "t1"}})
"""

from email_workflow.graph import build_workflow
from email_workflow.state import EmailState
from email_workflow.tools import get_case_types

__all__ = ["build_workflow", "EmailState", "get_case_types"]
