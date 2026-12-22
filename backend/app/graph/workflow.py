from __future__ import annotations

from typing import Callable, Optional

from langgraph.graph import END, START, StateGraph

from app.graph.nodes import (
    article_extractor_node,
    attribution_researcher_node,
    claim_researcher_node,
    evidence_evaluator_node,
    linguistic_analyzer_node,
    message_interpreter_node,
    report_generator_node,
    statement_classifier_node,
    statement_extractor_node,
    verdict_generator_node,
)
from app.graph.state import InvestigationState


def _has_researchable_claims(state: InvestigationState) -> str:
    if state.get("attribution_claims") or state.get("factual_claims"):
        return "research"
    return "skip_research"


def build_investigation_graph():
    """Construct the 10-node ANVESHAK AI LangGraph workflow (TRD Section 5)."""
    graph = StateGraph(InvestigationState)

    graph.add_node("message_interpreter", message_interpreter_node)
    graph.add_node("linguistic_analyzer", linguistic_analyzer_node)
    graph.add_node("statement_extractor", statement_extractor_node)
    graph.add_node("statement_classifier", statement_classifier_node)
    graph.add_node("attribution_researcher", attribution_researcher_node)
    graph.add_node("claim_researcher", claim_researcher_node)
    graph.add_node("article_extractor", article_extractor_node)
    graph.add_node("evidence_evaluator", evidence_evaluator_node)
    graph.add_node("verdict_generator", verdict_generator_node)
    graph.add_node("report_generator", report_generator_node)

    # 1. Start -> Interpreter
    graph.add_edge(START, "message_interpreter")

    # 2. Parallel fan-out: linguistic analysis & statement extraction
    graph.add_edge("message_interpreter", "linguistic_analyzer")
    graph.add_edge("message_interpreter", "statement_extractor")

    # 3. Join into statement_classifier
    graph.add_edge("linguistic_analyzer", "statement_classifier")
    graph.add_edge("statement_extractor", "statement_classifier")

    # 4. Conditional routing: skip external research if only opinions/instructions/questions
    graph.add_conditional_edges(
        "statement_classifier",
        _has_researchable_claims,
        {
            "research": "attribution_researcher",
            "skip_research": "evidence_evaluator",
        },
    )

    # 5. Sequential research -> article extraction -> evaluation -> verdict -> report
    graph.add_edge("attribution_researcher", "claim_researcher")
    graph.add_edge("claim_researcher", "article_extractor")
    graph.add_edge("article_extractor", "evidence_evaluator")
    graph.add_edge("evidence_evaluator", "verdict_generator")
    graph.add_edge("verdict_generator", "report_generator")
    graph.add_edge("report_generator", END)

    return graph.compile()


investigation_graph = build_investigation_graph()


def run_investigation_workflow(
    *,
    investigation_id: str,
    original_message: str,
    report_language: str,
    role: str = "general",
    category: Optional[str] = None,
    stage_callback: Optional[Callable[[str], None]] = None,
) -> InvestigationState:
    from app.core.roles import validate_role_and_category

    role_cfg, resolved_category = validate_role_and_category(role, category, input_type="text")
    initial_state: InvestigationState = {
        "investigation_id": investigation_id,
        "original_message": original_message,
        "report_language": report_language,
        "role": role_cfg.id,
        "category": resolved_category,
        "report_schema_version": role_cfg.report_schema_version,
        "stage_callback": stage_callback,
    }
    return investigation_graph.invoke(initial_state)
