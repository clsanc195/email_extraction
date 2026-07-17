from langgraph.graph import END, START, StateGraph

from email_workflow.nodes import (
    analyze_email,
    classify_case_type,
    human_review,
    route_after_classification,
)
from email_workflow.state import EmailState


def build_workflow(checkpointer=None):
    """Compile the email triage graph.

    The caller owns persistence: pass any LangGraph checkpointer
    (InMemorySaver, SqliteSaver, PostgresSaver, ...). A checkpointer is
    required for the human-in-the-loop interrupt/resume to work.
    """
    graph = StateGraph(EmailState)

    graph.add_node("analyze_email", analyze_email)
    graph.add_node("classify_case_type", classify_case_type)
    graph.add_node("human_review", human_review)

    graph.add_edge(START, "analyze_email")
    graph.add_edge("analyze_email", "classify_case_type")
    graph.add_conditional_edges(
        "classify_case_type",
        route_after_classification,
        {END: END, "human_review": "human_review"},
    )
    graph.add_edge("human_review", END)

    return graph.compile(checkpointer=checkpointer)
