"""
agent/nodes/risk.py — Severity and risk assessment node.

Uses llama-3.3-70b-versatile (the reasoning model) because:
  - Risk assessment requires multi-step clinical/regulatory reasoning
  - The model must consider batch size, product type, complaint category,
    and regulatory context (FDA 21 CFR Part 211.198, WHO GMP) together
  - Higher-quality reasoning justifies the latency tradeoff for this node

Outputs:
  - severity_suggested: Minor / Major / Critical
  - suggested_next_action: specific QA action string
  - initial_risk_assessment: 2-3 sentence risk paragraph

Note: If extraction_node already populated these fields from the complaint
text itself, this node will OVERRIDE them with a more considered assessment
that takes into account the full extracted context (including facility data
from facility_node which runs first).
"""
import logging
from app.agent.state import AgentState
from app.services.groq_client import call_reasoning_model

logger = logging.getLogger(__name__)

RISK_SYSTEM_PROMPT = """You are a senior pharmaceutical QA scientist with expertise in FDA 21 CFR Part 211
and WHO GMP complaint management. Assess the risk of the following complaint.

Severity tiers:
- Critical: Immediate patient safety risk (foreign contamination, sterility breach,
  potency deviation >20%, microbial contamination). Requires urgent regulatory notification consideration.
- Major: Significant product quality defect that may harm patients or cause product recall
  (discoloration, visible particles, packaging seal failure, >10% potency deviation).
  Requires QA investigation and possible market action.
- Minor: Cosmetic or administrative defect with no direct patient safety impact
  (labeling typo, cosmetic appearance, single unit issue).

Next Action options:
- "Route to QA Investigation & Issue Replacement" — for Major defects with clear customer impact
- "Laboratory investigation & manufacturing record review" — for contamination/potency issues
- "Initiate Urgent Field Safety Corrective Action" — for Critical/life-threatening defects
- "Document & Monitor — No Immediate Action Required" — for Minor defects
- "Contact customer for additional samples & conduct analytical testing" — when more info needed

Return JSON ONLY:
{
  "severity_suggested": "Minor|Major|Critical",
  "suggested_next_action": "...",
  "initial_risk_assessment": "2-3 sentence risk paragraph mentioning: probable root cause hypothesis, potential patient/batch impact, and recommended regulatory/QA disposition"
}"""


def risk_node(state: AgentState) -> dict:
    """
    Perform structured risk assessment using the reasoning model.
    Overrides extraction_node's preliminary severity with a more considered value.
    """
    extracted = state.get("extracted_fields", {})

    context = f"""
Product: {extracted.get('product_name', 'Unknown')}
Strength/Grade: {extracted.get('product_strength', 'N/A')}
Batch/Lot: {extracted.get('batch_lot_number', 'N/A')}
Affected Quantity: {extracted.get('affected_quantity', 'N/A')}
Complaint Category: {extracted.get('complaint_category', 'N/A')}
Originating Site: {extracted.get('originating_site_block', 'N/A')}
Impacted NPM: {extracted.get('impacted_npm', 'N/A')}
Complaint Description: {extracted.get('complaint_description', 'N/A')}
Customer: {extracted.get('customer_name', 'Unknown')}
"""

    try:
        if not extracted:
            return {"diff_fields": state.get("diff_fields", {})}

        result = call_reasoning_model(
            system_prompt=RISK_SYSTEM_PROMPT,
            user_prompt=f"Assess risk for this complaint:\n{context}\n\nReturn JSON only.",
        )

        # Validate severity value
        valid_severities = {"Minor", "Major", "Critical"}
        severity = result.get("severity_suggested", "Major")
        if severity not in valid_severities:
            severity = "Major"

        updated_fields = dict(extracted)
        diff = {}

        for key in ["severity_suggested", "suggested_next_action", "initial_risk_assessment"]:
            if result.get(key):
                updated_fields[key] = result[key]
                diff[key] = result[key]

        logger.info(f"Risk node: severity={severity}")
        return {
            "extracted_fields": updated_fields,
            "diff_fields": {**state.get("diff_fields", {}), **diff},
        }

    except Exception as e:
        logger.error(f"Risk node failed: {e}")
        return {"diff_fields": state.get("diff_fields", {})}
