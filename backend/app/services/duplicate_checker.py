"""
services/duplicate_checker.py — DB-side duplicate complaint detection.

Strategy: Checks new complaint against existing records for same-batch AND
same-product complaints (exact match on batch number, fuzzy on product name).
Also flags if the same customer submitted a complaint for the same category
within the past 90 days.

This is intentionally simple — a production system would use vector embeddings
or full-text search. For demo purposes this is sufficient and transparent.
"""
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.complaint import Complaint

logger = logging.getLogger(__name__)


def check_for_duplicates(
    db: Session,
    batch_lot_number: str | None,
    product_name: str | None,
    customer_name: str | None,
    complaint_category: str | None,
) -> str | None:
    """
    Returns a warning string if a likely duplicate is found, else None.
    Checks:
      1. Same batch/lot number + same product → almost certainly a duplicate
      2. Same customer + same category within 90 days → possible repeat
    """
    if not batch_lot_number and not (customer_name and complaint_category):
        return None

    warnings = []

    # Check 1: Same batch + product
    if batch_lot_number and product_name:
        existing = (
            db.query(Complaint)
            .filter(
                Complaint.batch_lot_number == batch_lot_number,
                Complaint.product_name.ilike(f"%{product_name.split()[0]}%"),
            )
            .first()
        )
        if existing:
            warnings.append(
                f"⚠️ Possible duplicate: Complaint {existing.complaint_id} already exists "
                f"for Batch {batch_lot_number} ({existing.product_name}), "
                f"filed on {existing.created_at.strftime('%d %b %Y')}."
            )

    # Check 2: Same customer + same category in last 90 days
    if customer_name and complaint_category:
        cutoff = datetime.utcnow() - timedelta(days=90)
        existing_cust = (
            db.query(Complaint)
            .filter(
                Complaint.customer_name.ilike(f"%{customer_name.split()[0]}%"),
                Complaint.complaint_category == complaint_category,
                Complaint.created_at >= cutoff,
            )
            .first()
        )
        if existing_cust:
            warnings.append(
                f"⚠️ Repeat complaint: {customer_name} filed a '{complaint_category}' "
                f"complaint within the past 90 days ({existing_cust.complaint_id})."
            )

    return " ".join(warnings) if warnings else None
