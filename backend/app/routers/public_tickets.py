
import logging

from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.connection import get_db
from app.database.models import Ticket, Message
from app.schemas.public_ticket import PublicTicketResponse,PublicMessageCreate
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from app.rate_limiter import limiter

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/public/tickets",
    tags=["Public Tickets"]
)


@router.get("/{ticket_number}", response_model=PublicTicketResponse)
@limiter.limit("20/minute")
def track_ticket(
    request: Request,
    ticket_number: str,
    email: str = Query(..., min_length=5, max_length=150),
    db: Session = Depends(get_db)
):
    # 1. Find the ticket and verify the customer's email.
    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.ticket_number == ticket_number,
            func.lower(Ticket.customer_email) == email.strip().lower()
        )
        .first()
    )

    if not ticket:
        logger.warning(
            "Public ticket lookup failed: ticket_number=%s",
            ticket_number,
        )
        raise HTTPException(
            status_code=404,
            detail="Ticket not found. Check your ticket number and email."
        )

    # 2. Fetch only public customer and agent messages.
    messages = (
        db.query(Message)
        .filter(
            Message.ticket_id == ticket.id,
            Message.is_internal.is_(False),
            Message.sender_type.in_(["customer", "agent"])
        )
        .order_by(Message.created_at.asc())
        .all()
    )

    # 3. Return only customer-visible information.
    return {
        "ticket_number": ticket.ticket_number,
        "status": ticket.status,
        "category": ticket.category,
        "created_at": ticket.created_at,
        "resolved_at": ticket.resolved_at,
        "messages": messages
    }
    
@router.post("/{ticket_number}/messages")
@limiter.limit("10/minute")
def send_customer_message(
    request: Request,
    ticket_number: str,
    message_data: PublicMessageCreate,
    email: str = Query(..., min_length=5, max_length=150),
    db: Session = Depends(get_db)
):
    # 1. Verify ticket ownership.
    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.ticket_number == ticket_number,
            func.lower(Ticket.customer_email) == email.strip().lower()
        )
        .first()
    )

    if not ticket:
        logger.warning(
            "Public customer reply failed: ticket_number=%s not found",
            ticket_number,
        )
        raise HTTPException(
            status_code=404,
            detail="Ticket not found. Check your ticket number and email."
        )

    # 2. Prevent messages on closed tickets.
    if ticket.status == "closed":
        logger.warning(
            "Public customer reply rejected: ticket_number=%s is closed",
            ticket_number,
        )
        raise HTTPException(
            status_code=400,
            detail="This ticket is closed. You cannot send additional messages."
        )

    # 3. Create a public customer message.
    new_message = Message(
        ticket_id=ticket.id,
        sender_type="customer",
        sender_id=None,
        content=message_data.content,
        is_internal=False
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    logger.info(
        "Customer message added: ticket_number=%s message_id=%s",
        ticket.ticket_number,
        new_message.id,
    )

    return new_message