from datetime import datetime, timezone
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Ticket, TicketEvent, User
from app.schemas.ticket import TicketStatusUpdate
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/tickets",
    tags=["Ticket Status"]
)


# Define valid status transitions
ALLOWED_TRANSITIONS = {
    "open": ["in_progress"],
    "in_progress": ["resolved", "closed"],
    "resolved": ["in_progress", "closed"],
    "closed": []
}


@router.patch("/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    data: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Check user permissions
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    # 2. Find ticket
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        logger.warning("Ticket status update failed: ticket_id=%s not found", ticket_id)
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    old_status = ticket.status
    new_status = data.status

    # 3. Prevent unnecessary updates
    if old_status == new_status:
        raise HTTPException(
            status_code=400,
            detail="Ticket already has this status"
        )

    # 4. Validate status transition
    allowed_statuses = ALLOWED_TRANSITIONS.get(
        old_status, []
    )

    if new_status not in allowed_statuses:
        logger.warning(
            "Invalid ticket status transition: ticket_id=%s from=%s to=%s",
            ticket.id,
            old_status,
            new_status,
        )
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change status from {old_status} to {new_status}"
        )

    try:
        # 5. Update ticket status
        ticket.status = new_status
        if new_status in ["resolved", "closed"]:
            ticket.resolved_at = datetime.now(timezone.utc)
        elif old_status == "resolved" and new_status == "in_progress":
            ticket.resolved_at = None
        # 6. Record status change in history
        event = TicketEvent(
            ticket_id=ticket.id,
            actor_id=current_user.id,
            event_type="STATUS_CHANGED",
            details=(
                f"Status changed from {old_status} "
                f"to {new_status} by {current_user.name}"
            )
        )

        db.add(event)

        # 7. Save changes
        db.commit()
        db.refresh(ticket)

        logger.info(
            "Ticket status changed: ticket_id=%s old_status=%s new_status=%s actor_id=%s",
            ticket.id,
            old_status,
            ticket.status,
            current_user.id,
        )

        return {
            "message": "Ticket status updated successfully",
            "ticket_id": ticket.id,
            "old_status": old_status,
            "new_status": ticket.status
        }

    except Exception:
        db.rollback()
        logger.exception("Failed to update status for ticket_id=%s", ticket_id)
        raise HTTPException(
            status_code=500,
            detail="Could not update ticket status"
        )