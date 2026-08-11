"""
routers/complaints.py — FastAPI CRUD endpoints for committed complaint records.

Endpoints:
  POST /api/complaints/commit  — Save a reviewed/approved complaint to the DB
  GET  /api/complaints         — List all complaints (paginated, newest first)
  GET  /api/complaints/{id}    — Full complaint details
  PATCH /api/complaints/{id}/status — Update complaint status (QA workflow)

The complaint_id is auto-generated in CC-YYYY-NNNNN format.
The sequence number is based on the count of complaints that year.
"""
import json
import logging
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.complaint import Complaint
from app.schemas.complaint import (
    ComplaintCommitRequest,
    ComplaintListItem,
    ComplaintDetail,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/complaints", tags=["complaints"])


def _generate_complaint_id(db: Session) -> str:
    """Generate sequential CC-YYYY-NNNNN complaint ID."""
    year = datetime.utcnow().year
    # Count complaints created this year to get the next sequence number
    count = db.query(func.count(Complaint.id)).filter(
        func.year(Complaint.created_at) == year
        if not str(db.bind.url).startswith("sqlite")
        else Complaint.complaint_id.like(f"CC-{year}-%")
    ).scalar() or 0
    return f"CC-{year}-{(count + 1):05d}"


def _parse_date(date_str: str | None) -> date | None:
    """Parse ISO date string to date object, return None on failure."""
    if not date_str:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%B %Y", "%b %Y"):
        try:
            parsed = datetime.strptime(date_str.strip(), fmt)
            return parsed.date()
        except ValueError:
            continue
    logger.warning(f"Could not parse date string: '{date_str}'")
    return None


@router.post("/commit", response_model=dict)
def commit_complaint(
    request: ComplaintCommitRequest,
    db: Session = Depends(get_db),
):
    """
    Commit a reviewed complaint to the QMS ledger (immutable record creation).
    The frontend sends this after the user has reviewed/corrected the AI output.
    Returns the generated complaint_id.
    """
    form = request.form_data
    complaint_id = _generate_complaint_id(db)

    try:
        complaint = Complaint(
            complaint_id=complaint_id,
            complaint_source=form.complaint_source,
            customer_name=form.customer_name,
            product_name=form.product_name,
            product_strength=form.product_strength,
            batch_lot_number=form.batch_lot_number,
            affected_quantity=form.affected_quantity,
            manufacturing_date=_parse_date(form.manufacturing_date),
            expiry_date=_parse_date(form.expiry_date),
            originating_site_block=form.originating_site_block,
            impacted_npm=form.impacted_npm,
            complaint_category=form.complaint_category,
            complaint_date=_parse_date(form.complaint_date),
            complaint_description=form.complaint_description,
            priority=form.priority,
            severity_suggested=form.severity_suggested,
            suggested_next_action=form.suggested_next_action,
            initial_risk_assessment=form.initial_risk_assessment,
            root_cause_suggestions=json.dumps(request.root_cause_suggestions),
            capa_recommendations=json.dumps(request.capa_recommendations),
            complaint_summary=request.complaint_summary,
            ai_risk_tier=request.ai_risk_tier,
            status="Pending Triage",
        )
        db.add(complaint)
        db.commit()
        db.refresh(complaint)

        logger.info(f"Complaint committed: {complaint_id}")
        return {
            "success": True,
            "complaint_id": complaint_id,
            "message": f"Complaint {complaint_id} has been committed to the QMS ledger."
        }

    except Exception as e:
        db.rollback()
        logger.error(f"Failed to commit complaint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=list[ComplaintListItem])
def list_complaints(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """List complaints newest-first with pagination."""
    complaints = (
        db.query(Complaint)
        .order_by(Complaint.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        ComplaintListItem(
            id=c.id,
            complaint_id=c.complaint_id,
            customer_name=c.customer_name,
            product_name=c.product_name,
            batch_lot_number=c.batch_lot_number,
            complaint_category=c.complaint_category,
            severity_suggested=c.severity_suggested,
            status=c.status,
            created_at=c.created_at.isoformat() if c.created_at else "",
        )
        for c in complaints
    ]


@router.get("/{complaint_id}", response_model=ComplaintDetail)
def get_complaint(complaint_id: str, db: Session = Depends(get_db)):
    """Retrieve full details of a single complaint by CC-YYYY-NNNNN ID."""
    complaint = db.query(Complaint).filter(
        Complaint.complaint_id == complaint_id
    ).first()
    if not complaint:
        raise HTTPException(status_code=404, detail=f"Complaint {complaint_id} not found")

    return ComplaintDetail(
        id=complaint.id,
        complaint_id=complaint.complaint_id,
        complaint_source=complaint.complaint_source,
        customer_name=complaint.customer_name,
        product_name=complaint.product_name,
        product_strength=complaint.product_strength,
        batch_lot_number=complaint.batch_lot_number,
        affected_quantity=complaint.affected_quantity,
        manufacturing_date=complaint.manufacturing_date.isoformat() if complaint.manufacturing_date else None,
        expiry_date=complaint.expiry_date.isoformat() if complaint.expiry_date else None,
        originating_site_block=complaint.originating_site_block,
        impacted_npm=complaint.impacted_npm,
        complaint_category=complaint.complaint_category,
        complaint_description=complaint.complaint_description,
        severity_suggested=complaint.severity_suggested,
        suggested_next_action=complaint.suggested_next_action,
        initial_risk_assessment=complaint.initial_risk_assessment,
        root_cause_suggestions=complaint.get_root_causes(),
        capa_recommendations=complaint.get_capa_steps(),
        complaint_summary=complaint.complaint_summary,
        ai_risk_tier=complaint.ai_risk_tier,
        status=complaint.status,
        created_at=complaint.created_at.isoformat() if complaint.created_at else "",
        updated_at=complaint.updated_at.isoformat() if complaint.updated_at else "",
    )


@router.patch("/{complaint_id}/status", response_model=dict)
def update_status(
    complaint_id: str,
    status: str,
    db: Session = Depends(get_db),
):
    """Update a complaint's QMS workflow status."""
    valid_statuses = [
        "Pending Triage",
        "Under Investigation",
        "CAPA Initiated",
        "Closed",
    ]
    if status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Valid values: {valid_statuses}"
        )
    complaint = db.query(Complaint).filter(
        Complaint.complaint_id == complaint_id
    ).first()
    if not complaint:
        raise HTTPException(status_code=404, detail=f"Complaint {complaint_id} not found")

    complaint.status = status
    db.commit()
    return {"success": True, "complaint_id": complaint_id, "status": status}
