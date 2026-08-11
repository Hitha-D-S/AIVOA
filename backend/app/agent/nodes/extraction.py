"""
agent/nodes/extraction.py — Structured field extraction node.

Uses the fast llama-3.1-8b-instant model to extract all 15 form fields
from the raw complaint text in a single call.

Prompt design rationale:
  - We provide the EXACT field names from the Pydantic schema as JSON keys
    to ensure the model outputs a parseable, schema-aligned response.
  - We enumerate the valid values for categorical fields (complaint_category,
    originating_site_block) to reduce hallucination.
  - Date fields are requested in ISO YYYY-MM-DD format.
  - Fields not mentioned in the complaint should be null (not fabricated).
  - The complaint_description is requested as a formal QMS-style paragraph,
    not a verbatim copy — this mirrors real pharma QMS documentation practice.
"""
import logging
from app.agent.state import AgentState
from app.services.groq_client import call_extraction_model

logger = logging.getLogger(__name__)

EXTRACTION_SYSTEM_PROMPT = """You are a pharmaceutical Quality Management System (QMS) AI assistant.
Your task is to extract structured complaint data from raw customer complaint text.

Extract ONLY information explicitly stated in the complaint. Do NOT fabricate or infer missing values.
For missing fields, use null. For dates, use ISO format YYYY-MM-DD.

Return a JSON object with EXACTLY these keys:
{
  "complaint_source": "How/where the complaint was received, e.g. 'Email', 'Phone', 'Pharmacy', 'Distributor'",
  "customer_name": "Full name of the complaining entity/company",
  "product_name": "Full pharmaceutical product name",
  "product_strength": "Dosage strength or API grade, e.g. '500 mg', 'IP/BP Grade'",
  "batch_lot_number": "Batch or lot number exactly as stated",
  "affected_quantity": "Quantity and unit, e.g. '12 capsules', '25 kg (1 HDPE Drum)'",
  "manufacturing_date": "YYYY-MM-DD or null",
  "expiry_date": "YYYY-MM-DD or null",
  "complaint_date": "Date the complaint was received/reported YYYY-MM-DD or null",
  "complaint_category": "One of: 'Product Defect - Discoloration', 'Foreign Matter Contamination', 'Packaging Defect', 'Potency Deviation', 'Labeling Error', 'Microbial Contamination', 'Dissolution Failure', 'Physical Defect' — choose closest match",
  "complaint_description": "A formal 2-3 sentence QMS-style complaint description. Write as: 'A complaint was received from [customer] regarding [issue] in [product], Batch [batch], [quantity] affected. [Detail of defect observed]. The matter has been escalated for quality investigation.'",
  "priority": "One of: 'Critical', 'High', 'Medium', 'Low' — based on urgency, patient safety impact, and regulatory obligation",
  "severity_suggested": "One of: 'Minor', 'Major', 'Critical' — based on patient safety impact",
  "suggested_next_action": "A specific QA action, e.g. 'Route to QA Investigation & Issue Replacement', 'Laboratory investigation & manufacturing record review'",
  "initial_risk_assessment": "2-3 sentence risk paragraph covering potential root cause and patient safety/regulatory implications"
}

Severity guidelines:
- Critical: Life-threatening, foreign contamination, sterility breach, potency deviation >20%
- Major: Significant quality defect, discoloration, packaging failure, visible particles
- Minor: Labeling issues, cosmetic defects with no safety impact

Priority guidelines:
- Critical: Immediate recall/patient safety risk — respond within 24 hours
- High: Significant defect requiring urgent investigation — 3-day response
- Medium: Quality complaint, no immediate safety risk — 7-day response
- Low: Cosmetic/labeling issue — standard 30-day response"""


def extraction_node(state: AgentState) -> dict:
    """
    Extract structured fields from the raw complaint text.
    Falls back to empty fields dict on Groq API failure so the form
    stays in a functional (manually-fillable) state.
    """
    raw_input = state.get("raw_input", "")
    input_source = state.get("input_source", "text")
    filename = state.get("filename")

    source_context = ""
    if filename:
        source_context = f"\n[This complaint was extracted from uploaded file: {filename}]\n"

    user_prompt = f"""Extract complaint data from the following {input_source.upper()} complaint:
{source_context}
---
{raw_input}
---

Return JSON only."""

    try:
        extracted = call_extraction_model(
            system_prompt=EXTRACTION_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )
        # Ensure all expected keys are present (fill missing with None)
        field_keys = [
            "complaint_source", "customer_name", "product_name", "product_strength",
            "batch_lot_number", "affected_quantity", "manufacturing_date", "expiry_date",
            "complaint_date", "complaint_category", "complaint_description",
            "priority", "severity_suggested", "suggested_next_action", "initial_risk_assessment",
        ]
        for key in field_keys:
            if key not in extracted:
                extracted[key] = None

        logger.info(f"Extraction node: extracted {sum(1 for v in extracted.values() if v)} fields")
        return {
            "extracted_fields": extracted,
            "diff_fields": extracted,  # On first pass, all fields are "changed"
        }

    except Exception as e:
        logger.error(f"Extraction node failed: {e}")
        # Return empty but structured dict so downstream nodes don't crash
        return {
            "extracted_fields": {},
            "diff_fields": {},
            "copilot_reply": (
                f"⚠️ I encountered an error during extraction: {str(e)[:200]}. "
                "Please fill the form manually or try again."
            ),
        }
