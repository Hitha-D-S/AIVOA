"""
agent/nodes/completeness.py — Completeness checker + copilot reply generator.

The final node in the graph. Two responsibilities:
  1. Check which required fields are still null/empty after extraction
     and return a list of missing_fields for the UI to display as warnings
  2. Generate the copilot's chat reply for first-extraction turns
     (correction turns generate their own reply in correction_node)

Required fields for a complaint to be QMS-complete (FDA 21 CFR Part 211.198
requires: product ID, batch number, complaint nature, date received, complainant):
"""
import logging
from app.agent.state import AgentState

logger = logging.getLogger(__name__)

# Fields required for regulatory-complete complaint records
REQUIRED_FIELDS = [
    "customer_name",
    "product_name",
    "batch_lot_number",
    "complaint_category",
    "complaint_description",
    "affected_quantity",
    "manufacturing_date",
]

# Human-readable labels for missing field warnings
FIELD_LABELS = {
    "customer_name": "Customer Name",
    "product_name": "Product Name",
    "batch_lot_number": "Batch / Lot Number",
    "complaint_category": "Complaint Category",
    "complaint_description": "Complaint Description",
    "affected_quantity": "Affected Quantity",
    "manufacturing_date": "Manufacturing Date",
    "complaint_source": "Complaint Source",
    "expiry_date": "Expiry Date",
}


def completeness_node(state: AgentState) -> dict:
    """
    Check for missing required fields and generate the final copilot chat reply.
    """
    extracted = state.get("extracted_fields", {})
    is_correction = state.get("is_correction", False)
    filename = state.get("filename")
    input_source = state.get("input_source", "text")

    # Step 1: Find missing required fields
    missing = [
        FIELD_LABELS.get(f, f)
        for f in REQUIRED_FIELDS
        if not extracted.get(f)
    ]

    # Step 2: Generate copilot reply (only for first-pass extraction turns)
    # Correction turns have already set copilot_reply in correction_node
    if not is_correction:
        existing_reply = state.get("copilot_reply", "")
        if "encountered an error" in existing_reply:
            # Do not overwrite error messages from extraction_node
            copilot_reply = existing_reply
        else:
            product = extracted.get("product_name", "the product")
            batch = extracted.get("batch_lot_number", "unknown batch")
            category = extracted.get("complaint_category", "quality complaint")
            severity = extracted.get("severity_suggested", "Major")
            customer = extracted.get("customer_name", "the customer")

            if filename:
                # File upload flow
                ext = filename.rsplit(".", 1)[-1].upper() if "." in filename else input_source.upper()
                base_reply = (
                    f"{ext} analysis complete. I've successfully extracted the {customer} complaint report. "
                    f"The issue is **{category}** in **{product}** (Batch: {batch}). "
                    f"Risk assessment: **{severity}**. Form populated on the left."
                )
            else:
                # Text paste flow
                base_reply = (
                    f"Extraction complete. I've identified a **{category}** complaint "
                    f"from **{customer}** regarding **{product}** (Batch: {batch}). "
                    f"Severity assessed as **{severity}**. The form on the left has been populated."
                )

            if missing:
                missing_str = ", ".join(missing)
                base_reply += (
                    f"\n\n⚠️ **Completeness check**: The following required fields could not be "
                    f"extracted and need manual input: {missing_str}."
                )
            else:
                base_reply += (
                    "\n\n✅ All required fields have been populated. "
                    "Review the form, make any corrections via chat, then click **Commit to QMS Ledger**."
                )

            copilot_reply = base_reply
    else:
        # Correction turn — keep the reply already set by correction_node
        copilot_reply = state.get("copilot_reply", "")

    logger.info(f"Completeness node: {len(missing)} missing fields")

    return {
        "missing_fields": missing,
        "copilot_reply": copilot_reply,
    }
