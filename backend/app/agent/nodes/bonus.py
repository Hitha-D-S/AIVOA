"""
agent/nodes/bonus.py — Bonus AI features node.

Implements all four bonus features as a single batched call to the reasoning model:
  1. Root Cause Recommendation — probable root cause categories
  2. CAPA Recommendation — draft Corrective & Preventive Action steps
  3. Complaint Summary — one-paragraph management-level summary
  4. AI Risk Classification — independent risk tier with justification

Why a single node: batching these into one LLM call reduces latency and API costs.
The reasoning model handles all four since they all benefit from contextual reasoning.

Completeness checking is done separately (no LLM needed — just checks for nulls).
"""
import logging
from app.agent.state import AgentState
from app.services.groq_client import call_reasoning_model

logger = logging.getLogger(__name__)

BONUS_SYSTEM_PROMPT = """You are a pharmaceutical QA expert. Given the complaint details, provide:

1. root_cause_suggestions: Array of 3 most probable root cause categories (strings)
   Use standard pharma root cause categories like:
   - "Raw Material Non-Conformance"
   - "Process Parameter Deviation"  
   - "Equipment Malfunction/Contamination"
   - "Primary Packaging Integrity Failure"
   - "Operator Error / Human Factor"
   - "Environmental Control Failure (Humidity/Temperature)"
   - "Storage/Transportation Mishandling"
   - "Cleaning Validation Failure"

2. capa_recommendations: Array of 4-5 specific CAPA action strings, e.g.:
   - "Retain and quarantine all units from Batch [X] pending laboratory analysis"
   - "Conduct visual inspection and analytical testing of retained samples"
   - "Review manufacturing batch records and process parameters for the batch"
   - "Issue replacement product to customer and obtain return authorisation"
   - "Initiate raw material supplier audit if material non-conformance suspected"
   - "Review and update packaging SOP to prevent recurrence"

3. complaint_summary: A single paragraph (3-5 sentences) suitable for management review.
   Start with "Complaint received from..." Include: customer, product, batch, defect type,
   quantity, severity, and recommended immediate action.

4. ai_risk_tier: "Critical" | "Major" | "Minor" — your independent AI classification
   (may differ from severity_suggested if context warrants)

Return JSON ONLY:
{
  "root_cause_suggestions": ["...", "...", "..."],
  "capa_recommendations": ["...", "...", "...", "...", "..."],
  "complaint_summary": "...",
  "ai_risk_tier": "..."
}"""


def bonus_node(state: AgentState) -> dict:
    """Generate root cause, CAPA, summary, and AI risk tier."""
    extracted = state.get("extracted_fields", {})

    context = f"""
Customer: {extracted.get('customer_name', 'Unknown')}
Product: {extracted.get('product_name', 'Unknown')} {extracted.get('product_strength', '')}
Batch: {extracted.get('batch_lot_number', 'N/A')}
Quantity Affected: {extracted.get('affected_quantity', 'N/A')}
Complaint Category: {extracted.get('complaint_category', 'N/A')}
Originating Site: {extracted.get('originating_site_block', 'N/A')}
Severity: {extracted.get('severity_suggested', 'N/A')}
Description: {extracted.get('complaint_description', 'N/A')}
Initial Risk Assessment: {extracted.get('initial_risk_assessment', 'N/A')}
"""

    try:
        result = call_reasoning_model(
            system_prompt=BONUS_SYSTEM_PROMPT,
            user_prompt=f"Provide root cause, CAPA, summary and risk tier for:\n{context}\n\nReturn JSON only.",
        )

        valid_tiers = {"Critical", "Major", "Minor"}
        ai_risk_tier = result.get("ai_risk_tier", "Major")
        if ai_risk_tier not in valid_tiers:
            ai_risk_tier = "Major"

        logger.info(f"Bonus node: ai_risk_tier={ai_risk_tier}, root_causes={len(result.get('root_cause_suggestions', []))}")

        return {
            "root_cause_suggestions": result.get("root_cause_suggestions", []),
            "capa_recommendations": result.get("capa_recommendations", []),
            "complaint_summary": result.get("complaint_summary"),
            "ai_risk_tier": ai_risk_tier,
        }

    except Exception as e:
        logger.error(f"Bonus node failed: {e}")
        return {
            "root_cause_suggestions": [],
            "capa_recommendations": [],
            "complaint_summary": None,
            "ai_risk_tier": None,
        }
