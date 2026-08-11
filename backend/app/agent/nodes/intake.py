"""
agent/nodes/intake.py — Intake/normalisation node.

First node in the graph. Its job is minimal:
  1. Determine if this is a first-pass extraction or a correction turn
  2. Normalise the raw input (strip whitespace, trim to model context limit)
  3. Add the user's raw message to the conversation history

Why this is a separate node (not merged with extraction):
  - Separation of concerns: file parsing happens BEFORE the graph runs,
    so by the time intake runs, raw_input is always a clean string.
  - The is_correction routing decision happens here and drives the
    conditional edge that sends corrections to correction_node directly,
    bypassing the full extraction pipeline.
"""
import logging
from langchain_core.messages import HumanMessage
from app.agent.state import AgentState

logger = logging.getLogger(__name__)

# Maximum characters to send to the model (safety limit for context window)
MAX_INPUT_CHARS = 8000


def intake_node(state: AgentState) -> dict:
    """
    Normalise input and decide: first extraction or correction turn.
    Returns partial state update dict.
    """
    raw = state.get("raw_input", "").strip()

    # Truncate very long documents to stay within model context limits
    if len(raw) > MAX_INPUT_CHARS:
        logger.warning(f"Input truncated from {len(raw)} to {MAX_INPUT_CHARS} chars")
        raw = raw[:MAX_INPUT_CHARS] + "\n\n[...document truncated for processing...]"

    # A turn is a correction if: previous extraction exists AND
    # the current message is clearly a correction (short, conversational)
    # rather than a full complaint document.
    existing_fields = state.get("extracted_fields", {})
    turn_number = state.get("turn_number", 1)

    # Heuristic: if we already have extracted fields AND this looks conversational
    # (short message, not a formal complaint document), treat as correction
    is_correction = (
        bool(existing_fields) and
        turn_number > 1 and
        len(raw) < 2000  # Long text = new document; short = correction message
    )

    logger.info(f"Intake node: turn={turn_number}, is_correction={is_correction}")

    return {
        "raw_input": raw,
        "is_correction": is_correction,
        "messages": [HumanMessage(content=raw)],
    }
