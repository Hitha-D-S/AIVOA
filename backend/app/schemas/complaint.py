"""
schemas/complaint.py — Pydantic models for request/response validation.

These schemas are the contract between the LangGraph agent and the frontend.
ComplaintFormData maps 1:1 to the left-panel form fields.
Every field is Optional[str] because:
  - The agent may only partially extract data on the first pass
  - The frontend starts with placeholder text and fills fields incrementally
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel


class ComplaintFormData(BaseModel):
    """
    The core extracted data payload — returned by the LangGraph agent
    and sent back by the frontend on 'Commit to QMS Ledger'.

    Date fields are kept as Optional[str] (ISO format YYYY-MM-DD) rather
    than date objects so they survive JSON round-trips without custom serializers.
    """
    # Section 1: Origin & Customer Details
    complaint_source: Optional[str] = None
    customer_name: Optional[str] = None

    # Section 2: Product & Batch Identification
    product_name: Optional[str] = None
    product_strength: Optional[str] = None
    batch_lot_number: Optional[str] = None
    affected_quantity: Optional[str] = None
    manufacturing_date: Optional[str] = None   # ISO date string: YYYY-MM-DD
    expiry_date: Optional[str] = None

    # Section 3: Facility & Material Impact
    originating_site_block: Optional[str] = None
    impacted_npm: Optional[str] = None

    # Section 4: Defect Analysis
    complaint_category: Optional[str] = None
    complaint_date: Optional[str] = None           # Date complaint was received (YYYY-MM-DD)
    complaint_description: Optional[str] = None    # AI-synthesized formal QMS text

    # Initial Assessment & Priority
    priority: Optional[str] = None                 # Critical | High | Medium | Low

    # AI Copilot Risk Assessment
    severity_suggested: Optional[str] = None       # Minor | Major | Critical
    suggested_next_action: Optional[str] = None
    initial_risk_assessment: Optional[str] = None


class CopilotMessageRequest(BaseModel):
    """Payload for POST /api/copilot/message (text-only turn)."""
    session_id: Optional[str] = None   # None on first turn; UUID returned after
    message: str


class CopilotResponse(BaseModel):
    """Response from the copilot endpoint after processing one turn."""
    session_id: str
    reply: str                           # The copilot's chat message to display
    form_data: ComplaintFormData         # Full current extracted state
    diff_fields: dict                    # Only fields changed THIS turn (for highlight)
    missing_fields: list[str] = []      # Completeness checker output
    root_cause_suggestions: list[str] = []
    capa_recommendations: list[str] = []
    complaint_summary: Optional[str] = None
    ai_risk_tier: Optional[str] = None
    duplicate_warning: Optional[str] = None


class ComplaintCommitRequest(BaseModel):
    """
    Sent when user clicks 'Commit to QMS Ledger'.
    Contains the full form (possibly manually edited after AI extraction)
    plus the bonus AI fields from the agent.
    """
    session_id: Optional[str] = None
    form_data: ComplaintFormData
    root_cause_suggestions: list[str] = []
    capa_recommendations: list[str] = []
    complaint_summary: Optional[str] = None
    ai_risk_tier: Optional[str] = None


class ComplaintListItem(BaseModel):
    """Lightweight record for the complaint history list page."""
    id: int
    complaint_id: str
    customer_name: Optional[str]
    product_name: Optional[str]
    batch_lot_number: Optional[str]
    complaint_category: Optional[str]
    severity_suggested: Optional[str]
    status: str
    created_at: str

    model_config = {"from_attributes": True}


class ComplaintDetail(ComplaintFormData):
    """Full complaint record returned by GET /api/complaints/{id}."""
    id: int
    complaint_id: str
    root_cause_suggestions: list[str] = []
    capa_recommendations: list[str] = []
    complaint_summary: Optional[str] = None
    ai_risk_tier: Optional[str] = None
    status: str
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
