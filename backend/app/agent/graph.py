"""
agent/graph.py — LangGraph StateGraph definition (the orchestration core).

Graph topology:
                    START
                      │
                  intake_node
                      │
           ┌──────────┴──────────┐
           │ (is_correction=True) │ (is_correction=False)
           │
    correction_node        extraction_node
           │                     │
           │                  risk_node
           │                     │
           └──────┬──────────────┘
                  │
             bonus_node (only on first extraction; skipped on corrections)
                  │
           completeness_node
                  │
                 END

The conditional routing at intake_node is what enables the correction loop:
- Turn 1 (first extraction): goes through full extraction → facility → risk → bonus
- Turn 2+ (correction): short-circuits directly to correction_node, which
  diffs only the changed fields, then goes to completeness for reply generation

The graph is compiled once at module load time (compile() is not called on
every request — the compiled graph object is reused). State is passed in
explicitly each call, so the graph itself is stateless; state lives in the DB.
"""
import logging
from langgraph.graph import StateGraph, START, END
from app.agent.state import AgentState
from app.agent.nodes import (
    intake_node,
    extraction_node,
    risk_node,
    bonus_node,
    correction_node,
    completeness_node,
)

logger = logging.getLogger(__name__)


def _route_after_intake(state: AgentState) -> str:
    """
    Conditional edge function: routes to correction_node if this is a
    follow-up correction turn, otherwise proceeds with full extraction.
    """
    if state.get("is_correction", False):
        return "correction"
    return "extraction"


def _route_after_correction_or_risk(state: AgentState) -> str:
    """
    After correction_node or risk_node, decide whether to run bonus_node.
    Bonus features only run on the first extraction (not on corrections,
    which would be slow and the corrections don't change root cause context).
    """
    if state.get("is_correction", False):
        return "completeness"
    return "bonus"


# Build the graph
builder = StateGraph(AgentState)

# Add all nodes
builder.add_node("intake", intake_node)
builder.add_node("extraction", extraction_node)
builder.add_node("risk", risk_node)
builder.add_node("bonus", bonus_node)
builder.add_node("correction", correction_node)
builder.add_node("completeness", completeness_node)

# Entry point
builder.add_edge(START, "intake")

# Conditional routing after intake
builder.add_conditional_edges(
    "intake",
    _route_after_intake,
    {
        "extraction": "extraction",
        "correction": "correction",
    },
)

# First-extraction path
builder.add_edge("extraction", "risk")

# After risk: route to bonus (first pass) or completeness (correction)
builder.add_conditional_edges(
    "risk",
    _route_after_correction_or_risk,
    {
        "bonus": "bonus",
        "completeness": "completeness",
    },
)
builder.add_edge("bonus", "completeness")

# Correction path: correction → completeness
builder.add_conditional_edges(
    "correction",
    _route_after_correction_or_risk,
    {
        "bonus": "bonus",       # Unused but defined for graph validity
        "completeness": "completeness",
    },
)

# Terminal node
builder.add_edge("completeness", END)

# Compile the graph once — this object is reused across all requests
complaint_graph = builder.compile()

logger.info("LangGraph complaint processing graph compiled successfully")
