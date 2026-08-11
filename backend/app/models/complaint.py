"""
models/complaint.py — SQLAlchemy ORM model for the complaints table.

Regulatory context: Under FDA 21 CFR Part 211.198 and WHO GMP, every
complaint record must include batch/lot traceability, complaint category,
severity, and disposition — these columns map directly to those requirements.

The complaint_id follows the format CC-YYYY-NNNNN (e.g., CC-2026-00001)
to match standard pharma QMS numbering conventions.
"""
import json
from datetime import datetime, date
from sqlalchemy import String, Text, Date, DateTime, Integer, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    # --- Primary key & QMS identifier ---
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    complaint_id: Mapped[str] = mapped_column(String(20), unique=True, index=True)

    # --- Section 1: Origin & Customer Details ---
    complaint_source: Mapped[str | None] = mapped_column(String(100))
    customer_name: Mapped[str | None] = mapped_column(String(200))

    # --- Section 2: Product & Batch Identification ---
    product_name: Mapped[str | None] = mapped_column(String(200))
    product_strength: Mapped[str | None] = mapped_column(String(100))
    batch_lot_number: Mapped[str | None] = mapped_column(String(100))
    affected_quantity: Mapped[str | None] = mapped_column(String(100))
    manufacturing_date: Mapped[date | None] = mapped_column(Date)
    expiry_date: Mapped[date | None] = mapped_column(Date)

    # --- Section 3: Facility & Material Impact ---
    originating_site_block: Mapped[str | None] = mapped_column(String(100))
    impacted_npm: Mapped[str | None] = mapped_column(String(300))

    # --- Section 4: Defect Analysis ---
    complaint_category: Mapped[str | None] = mapped_column(String(200))
    complaint_date: Mapped[date | None] = mapped_column(Date)        # date complaint received
    complaint_description: Mapped[str | None] = mapped_column(Text)  # AI-synthesized

    # --- Initial Assessment & Priority ---
    priority: Mapped[str | None] = mapped_column(String(50))         # Critical/High/Medium/Low

    # --- AI Copilot Risk Assessment ---
    severity_suggested: Mapped[str | None] = mapped_column(String(50))   # Minor/Major/Critical
    suggested_next_action: Mapped[str | None] = mapped_column(Text)
    initial_risk_assessment: Mapped[str | None] = mapped_column(Text)

    # --- Bonus AI features (stored as JSON arrays where applicable) ---
    root_cause_suggestions: Mapped[str | None] = mapped_column(Text)   # JSON array
    capa_recommendations: Mapped[str | None] = mapped_column(Text)     # JSON array
    complaint_summary: Mapped[str | None] = mapped_column(Text)
    ai_risk_tier: Mapped[str | None] = mapped_column(String(50))       # Critical/Major/Minor

    # --- QMS workflow status ---
    # Lifecycle: Pending Triage → Under Investigation → CAPA Initiated → Closed
    status: Mapped[str] = mapped_column(String(50), default="Pending Triage")

    # --- Audit timestamps ---
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    def get_root_causes(self) -> list[str]:
        """Deserialise root_cause_suggestions from JSON string."""
        if self.root_cause_suggestions:
            return json.loads(self.root_cause_suggestions)
        return []

    def get_capa_steps(self) -> list[str]:
        """Deserialise capa_recommendations from JSON string."""
        if self.capa_recommendations:
            return json.loads(self.capa_recommendations)
        return []


class ComplaintSession(Base):
    """
    Stores serialised LangGraph AgentState per session (keyed by session_id UUID).
    This enables the conversational correction loop — the graph resumes from
    the previous state on every follow-up message, so corrections can diff
    against the existing extracted values.
    """
    __tablename__ = "complaint_sessions"

    session_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    state_json: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
