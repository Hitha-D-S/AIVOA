"""
agent/state.py — LangGraph AgentState definition.

This TypedDict is the shared memory of the entire complaint-processing graph.
Every node reads from it and returns a partial dict to update it.

Key design decision: `messages` uses the `add_messages` reducer, which APPENDS
new messages rather than replacing the list. This is what enables the multi-turn
correction loop — conversation history is preserved across turns.

`extracted_fields` holds the CURRENT best extraction of all form fields.
On a correction turn, the correction_node diffs the new partial extraction
against this value and returns only the changed keys in `diff_fields`.
"""
from typing import Annotated, Optional, Any
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    # --- Conversation history (append-only via reducer) ---
    messages: Annotated[list[BaseMessage], add_messages]

    # --- Input for the current turn ---
    raw_input: str           # The raw text (from paste or file extraction)
    turn_number: int         # Increments each turn; >1 means correction mode
    is_correction: bool      # True if this is a follow-up correction message
    input_source: str        # "text" | "pdf" | "docx" | "txt" | "eml"
    filename: Optional[str]  # Original filename if uploaded

    # --- Core extracted form fields ---
    extracted_fields: dict[str, Any]   # Maps to ComplaintFormData fields

    # --- Diff for this turn (correction loop output) ---
    diff_fields: dict[str, Any]        # Only fields changed this turn

    # --- Copilot's reply to show in chat ---
    copilot_reply: str

    # --- Bonus AI feature outputs ---
    missing_fields: list[str]
    root_cause_suggestions: list[str]
    capa_recommendations: list[str]
    complaint_summary: Optional[str]
    ai_risk_tier: Optional[str]
    duplicate_warning: Optional[str]
