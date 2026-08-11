"""
agent/nodes/correction.py — Conversational correction loop node.

This is the critical feature the demo spends most time on.

How it works:
  1. User sends a natural-language correction (e.g. "ah sorry the batch number
     is BMX240602 and affected quantity is 48 capsules")
  2. This node uses the fast extraction model to parse ONLY the corrections
     from the message — it gets a partial dict of changed fields
  3. It diffs against the existing extracted_fields to find what changed
  4. It generates a specific confirming reply (e.g. "Got it. I have updated
     the Batch / Lot Number to 'BMX240602' and the Affected Quantity to
     '48 capsules' in the form.")
  5. Returns updated extracted_fields + diff_fields (only changed keys)

The frontend uses diff_fields to animate only the changed form inputs,
giving the user precise visual feedback about what was updated.

Design decision: We pass the CURRENT extracted state to the model so it
understands what fields already exist and can intelligently merge corrections.
"""
import json
import logging
from app.agent.state import AgentState
from app.services.groq_client import call_extraction_model, call_reasoning_model_text

logger = logging.getLogger(__name__)

CORRECTION_EXTRACTION_PROMPT = """You are a pharmaceutical QMS form correction assistant.
The user has provided a correction or update to a complaint form that was previously filled.
Extract ONLY the fields that the user explicitly mentioned correcting or updating.

IMPORTANT: Return null for any field NOT explicitly mentioned in the correction.
Do NOT re-extract or guess fields from the original complaint.

Available fields (return only the ones the user mentioned):
{
  "complaint_source": null,
  "customer_name": null,
  "product_name": null,
  "product_strength": null,
  "batch_lot_number": null,
  "affected_quantity": null,
  "manufacturing_date": null,
  "expiry_date": null,
  "originating_site_block": null,
  "impacted_npm": null,
  "complaint_category": null,
  "complaint_description": null,
  "severity_suggested": null,
  "suggested_next_action": null,
  "initial_risk_assessment": null
}

Return JSON with only the fields the user corrected (others as null)."""

# Human-readable labels for generating the confirmation message
FIELD_LABELS = {
    "complaint_source": "Complaint Source",
    "customer_name": "Customer Name",
    "product_name": "Product Name",
    "product_strength": "Product Strength / Grade",
    "batch_lot_number": "Batch / Lot Number",
    "affected_quantity": "Affected Quantity",
    "manufacturing_date": "Manufacturing Date",
    "expiry_date": "Expiry Date",
    "originating_site_block": "Originating Site Block",
    "impacted_npm": "Impacted Non-Product Materials",
    "complaint_category": "Complaint Category",
    "complaint_description": "Complaint Description",
    "severity_suggested": "Severity (Suggested)",
    "suggested_next_action": "Suggested Next Action",
    "initial_risk_assessment": "Initial Risk Assessment",
}


def correction_node(state: AgentState) -> dict:
    """
    Parse a correction message, diff against current form state,
    and generate a precise confirming reply.
    """
    correction_text = state.get("raw_input", "")
    existing_fields = state.get("extracted_fields", {})

    # Step 1: Extract only the corrected fields from the message
    user_prompt = f"""Current form state (for context only, do NOT re-extract from this):
{json.dumps({k: v for k, v in existing_fields.items() if v}, indent=2)}

User correction message:
"{correction_text}"

Extract ONLY the fields the user explicitly corrected. Return JSON only."""

    try:
        corrections = call_extraction_model(
            system_prompt=CORRECTION_EXTRACTION_PROMPT,
            user_prompt=user_prompt,
        )

        # Step 2: Build diff — only fields with non-null new values
        diff = {
            k: v
            for k, v in corrections.items()
            if v is not None and v != existing_fields.get(k)
        }

        if not diff:
            # Model found no corrections — be honest with the user
            return {
                "diff_fields": {},
                "copilot_reply": (
                    "I reviewed your message but couldn't identify specific field "
                    "corrections. Could you clarify which fields you'd like to update? "
                    "For example: 'The batch number should be X' or 'Change the quantity to Y.'"
                ),
            }

        # Step 3: Merge corrections into existing fields
        updated_fields = {**existing_fields, **diff}

        # Step 4: Generate a human-readable confirmation message
        changed_items = []
        for field, new_value in diff.items():
            label = FIELD_LABELS.get(field, field.replace("_", " ").title())
            changed_items.append(f"**{label}** to '{new_value}'")

        if len(changed_items) == 1:
            changes_str = changed_items[0]
        elif len(changed_items) == 2:
            changes_str = f"{changed_items[0]} and {changed_items[1]}"
        else:
            changes_str = ", ".join(changed_items[:-1]) + f", and {changed_items[-1]}"

        reply = (
            f"Got it. I have updated the {changes_str} in the form. "
            "Please review the highlighted field(s) on the left and confirm before committing."
        )

        logger.info(f"Correction node: updated {len(diff)} fields: {list(diff.keys())}")

        return {
            "extracted_fields": updated_fields,
            "diff_fields": diff,
            "copilot_reply": reply,
        }

    except Exception as e:
        logger.error(f"Correction node failed: {e}")
        return {
            "diff_fields": {},
            "copilot_reply": (
                f"I encountered an error processing the correction: {str(e)[:200]}. "
                "Please update the field manually in the form."
            ),
        }
