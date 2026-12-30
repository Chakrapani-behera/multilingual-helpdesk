from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException,Request
from sqlalchemy.orm import Session
from app.rate_limiter import limiter
from app.database.connection import get_db
from app.database.models import Ticket, Message, TicketEvent, User
from app.schemas.ticket import MessageCreate, MessageResponse
from app.services.auth_service import get_current_user
from app.services.reply_service import generate_reply
import logging 
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/tickets", tags=["Messages"])


@router.post("/{ticket_id}/messages", response_model=MessageResponse)
def create_ticket_message(
    ticket_id: int,
    data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        logger.warning("Message creation failed: ticket_id=%s not found", ticket_id)
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    message = Message(
        ticket_id=ticket.id,
        sender_type="agent",
        sender_id=current_user.id,
        content=data.content,
        is_internal=data.is_internal
    )

    db.add(message)

    if not data.is_internal and ticket.first_response_at is None:
        ticket.first_response_at = datetime.now(timezone.utc)

    event = TicketEvent(
        ticket_id=ticket.id,
        actor_id=current_user.id,
        event_type=(
            "INTERNAL_NOTE_ADDED"
            if data.is_internal
            else "AGENT_REPLIED"
        ),
        details=(
            "Agent added an internal note"
            if data.is_internal
            else "Agent sent a customer reply"
        )
    )

    db.add(event)

    try:
        db.commit()
        db.refresh(message)
    except Exception:
        db.rollback()
        logger.exception("Failed to save message for ticket_id=%s", ticket_id)
        raise HTTPException(
            status_code=500,
            detail="Could not save message"
        )

    if data.is_internal:
        logger.info(
            "Internal note added: ticket_id=%s message_id=%s actor_id=%s",
            ticket.id,
            message.id,
            current_user.id,
        )
    else:
        logger.info(
            "Customer reply sent: ticket_id=%s message_id=%s actor_id=%s",
            ticket.id,
            message.id,
            current_user.id,
        )

    return message


@router.post("/{ticket_id}/draft-reply")
@limiter.limit("10/minute")
async def create_ai_reply_draft(
    request:Request,
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only agents and admins can generate reply drafts"
        )

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        logger.warning("Message creation failed: ticket_id=%s not found", ticket_id)
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    # Fetch only public messages.
    messages = (
        db.query(Message)
        .filter(
            Message.ticket_id == ticket_id,
            Message.is_internal == False
        )
        .order_by(Message.created_at.asc())
        .all()
    )

    if not messages:
        raise HTTPException(
            status_code=400,
            detail="No public conversation available"
        )

    conversation = [
        {
            "sender": message.sender_type,
            "content": message.content
        }
        for message in messages
    ]

    try:
        logger.info(
            "AI reply draft requested: ticket_id=%s actor_id=%s",
            ticket.id,
            current_user.id,
        )
        draft = await generate_reply(
            language=ticket.language,
            conversation=conversation,
            db=db
        )

        return {
            "ticket_id": ticket.id,
            "language": ticket.language,
            "draft_reply": draft
        }

    except Exception:
        logger.exception(
            "Failed to generate reply draft for ticket %s",
            ticket_id
        )

        raise HTTPException(
            status_code=502,
            detail="Could not generate AI reply. Please try again."
        )