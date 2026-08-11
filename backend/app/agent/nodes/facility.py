"""
agent/nodes/facility.py — Facility and NPM classification node.

Determines:
  1. originating_site_block — which manufacturing area is responsible
     (Manufacturing, Packaging, Warehouse/Storage, Distribution)
  2. impacted_npm — Non-Product Materials affected (primary packaging,
     secondary packaging, storage containers, labels, etc.)

This is a separate node from extraction because:
  - Facility classification requires domain-specific pharma manufacturing
    knowledge about which defect types map to which site blocks.
  - Keeping it separate means it can be independently improved or swapped
    for a rule-based classifier without touching the extraction node.

Uses the fast extraction model since this is still a classification task.
"""
import logging
from app.agent.state import AgentState
from app.services.groq_client import call_extraction_model

logger = logging.getLogger(__name__)

FACILITY_SYSTEM_PROMPT = """You are a pharmaceutical manufacturing QMS specialist.
Based on the complaint data provided, determine:
1. The most likely originating_site_block (where the defect originated)
2. The impacted_npm (Non-Product Materials — packaging, containers, labels affected)

originating_site_block options (choose exactly one):
- "Manufacturing" — defect originates in the manufacturing/production process
  (discoloration, potency deviation, dissolution failure, foreign particles from process)
- "Packaging" — defect is in the packaging operation
  (packaging defect, wrong label, incorrect quantity, seal failure)
- "Warehouse/Storage" — defect caused by storage conditions
  (moisture ingress, temperature excursion, container integrity)
- "Distribution" — defect caused during transport/distribution
  (physical damage, cold chain breach)

impacted_npm examples (describe specifically):
- "Primary Packaging (Bottle)" — for tablets/capsules in bottles
- "Primary Packaging (Blister Pack)" — for blister-packaged solids
- "Primary Packaging (HDPE Drum)" — for API bulk materials
- "Primary Packaging (Ampoule/Vial)" — for injectables
- "Secondary Packaging (Carton)" — for outer carton issues
- "Container Labels" — for labeling defects
- Combine if multiple: "Primary Packaging (Bottle), Container Labels"

Return JSON ONLY:
{
  "originating_site_block": "...",
  "impacted_npm": "..."
}"""


def facility_node(state: AgentState) -> dict:
    """
    Classify originating site block and impacted NPM from extracted complaint data.
    Merges results into extracted_fields. Falls back to existing values on failure.
    """
    extracted = state.get("extracted_fields", {})

    # If already classified (e.g. from a previous turn), skip re-classification
    if (
        extracted.get("originating_site_block") and
        extracted.get("impacted_npm")
    ):
        logger.info("Facility node: using already-classified site block / NPM")
        return {"diff_fields": state.get("diff_fields", {})}

    # Build a compact summary for the classification prompt
    complaint_summary = f"""
Product: {extracted.get('product_name', 'Unknown')}
Category: {extracted.get('complaint_category', 'Unknown')}
Description: {extracted.get('complaint_description', extracted.get('raw_input_preview', 'N/A'))}
Affected Quantity: {extracted.get('affected_quantity', 'Unknown')}
"""

    try:
        result = call_extraction_model(
            system_prompt=FACILITY_SYSTEM_PROMPT,
            user_prompt=f"Classify this complaint:\n{complaint_summary}\n\nReturn JSON only.",
        )
        # Merge facility fields into extracted_fields
        updated_fields = dict(extracted)
        diff = {}

        for key in ["originating_site_block", "impacted_npm"]:
            if result.get(key):
                updated_fields[key] = result[key]
                diff[key] = result[key]

        logger.info(f"Facility node: site={result.get('originating_site_block')}, npm={result.get('impacted_npm')}")
        return {
            "extracted_fields": updated_fields,
            "diff_fields": {**state.get("diff_fields", {}), **diff},
        }

    except Exception as e:
        logger.error(f"Facility node failed: {e}")
        return {"diff_fields": state.get("diff_fields", {})}
