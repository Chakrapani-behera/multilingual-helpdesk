import asyncio
import logging

from openai import APIConnectionError, APIStatusError, RateLimitError
from fastapi import APIRouter, Depends, HTTPException, Query,Request
from sqlalchemy.orm import Session, joinedload, selectinload
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from app.rate_limiter import limiter

from app.services.sla_service import (
    get_sla_status,
    get_remaining_sla_time,
    calculate_sla_deadlines
)
from app.database.connection import get_db
from app.database.models import (
    Ticket,
    Queue,
    Message,
    TicketEvent,
    User,
    ClassificationFeedback,
    
)

from app.schemas.ticket import (
    TicketReview,
    TicketCreate,
    TicketResponse,
    TicketListResponse,
    TicketDetailResponse,
    EmailTicketImport,
    ManualClassification
)

from app.services.auth_service import get_current_user
from app.services.classification_service import classify_ticket
from app.services.routing_service import route_ticket

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])

MAX_ATTEMPTS = 3


def is_daily_quota_error(exc):
    """Check whether the AI provider's daily request quota is exhausted."""

    if isinstance(exc, RateLimitError):
        error_message = str(exc).lower()

        return (
            "requests per day" in error_message
            or "(rpd)" in error_message
            or "daily quota" in error_message
            or "quota exceeded" in error_message
        )

    return False


def is_retryable_error(exc):
    """Determine whether an AI provider error should be retried."""

    if isinstance(exc, APIConnectionError):
        return True

    # Do not retry when the daily quota is exhausted.
    if is_daily_quota_error(exc):
        return False

    # Retry temporary rate-limit errors.
    if isinstance(exc, RateLimitError):
        return True

    # Retry server-side errors.
    if isinstance(exc, APIStatusError):
        return exc.status_code >= 500

    return False


def get_retry_delay(exc, attempt):
    """Calculate the delay before retrying."""

    if isinstance(exc, APIStatusError):
        retry_after = exc.response.headers.get("retry-after")

        if retry_after:
            try:
                return float(retry_after)
            except (ValueError, TypeError):
                pass

    # Exponential backoff: 5, 10, 20 seconds.
    return min(5 * (2 ** (attempt - 1)), 30)


@router.post("/", response_model=TicketResponse, status_code=201)
@limiter.limit("5/minute")
async def create_ticket(
    request: Request,
    data: TicketCreate,
    db: Session = Depends(get_db)
):

    # Find Triage queue
    triage_queue = (
        db.query(Queue)
        .filter(Queue.name == "Triage")
        .first()
    )

    if not triage_queue:
        logger.error("Ticket creation failed: Triage queue not found")
        raise HTTPException(
            status_code=500,
            detail="Triage queue not found. Run the seed script."
        )

    try:
        # 1. Create ticket
        created_at = datetime.now(timezone.utc)
        ticket = Ticket(
            ticket_number=f"TKT-{uuid4().hex[:8].upper()}",
            customer_name=data.customer_name,
            customer_email=data.customer_email,
            status="open",
            queue_id=triage_queue.id,
            classification_status="pending",
            classification_attempts=0,
            is_synthetic=False,
            created_at=created_at
        )
        first_due, resolution_due = calculate_sla_deadlines(
            ticket.created_at
        )
        ticket.first_response_due_at = first_due
        ticket.resolution_due_at = resolution_due
        db.add(ticket)
        db.flush()

        # 2. Save original customer message
        message = Message(
            ticket_id=ticket.id,
            sender_type="customer",
            content=data.message,
            is_internal=False
        )

        db.add(message)

        # 3. Record ticket creation
        event = TicketEvent(
            ticket_id=ticket.id,
            event_type="CREATED",
            details="Ticket submitted by customer."
        )

        db.add(event)

        # IMPORTANT: Save ticket before calling Groq
        db.commit()
        db.refresh(ticket)
        logger.info(
            "Ticket created: ticket_id=%s ticket_number=%s",
            ticket.id,
            ticket.ticket_number,
        )

    except Exception:
        db.rollback()
        logger.exception("Ticket creation failed")

        raise HTTPException(
            status_code=500,
            detail="Could not create ticket"
        )

    # 4. Attempt classification
    for attempt in range(1, MAX_ATTEMPTS + 1):

        ticket.classification_status = "processing"
        ticket.classification_attempts = attempt

        db.commit()

        try:
            result = await classify_ticket(data.message,db)

            # 5. Apply database-driven routing rules
            routing_result = route_ticket(db, result)

            target_queue = routing_result["queue"]
            matched_rule = routing_result["rule"]

            # 6. Save classification results
            ticket.language = result["language"]
            ticket.script = result["script"]
            ticket.category = result["category"]
            ticket.urgency = routing_result["urgency"]
            ticket.confidence = result["confidence"]

            ticket.predicted_language = result["language"]
            ticket.predicted_script = result["script"]
            ticket.predicted_category = result["category"]
            ticket.predicted_urgency = result["urgency"]
            ticket.predicted_confidence = result["confidence"]

            # 7. Save original AI routing decision
            ticket.predicted_queue_id = target_queue.id

            # Assign ticket to the selected queue
            ticket.queue_id = target_queue.id

            ticket.classification_status = "completed"
            ticket.classification_error = None
            

            # 8. Record routing event
            routing_event = TicketEvent(
                ticket_id=ticket.id,
                event_type="ROUTED",
                details=(
                    f"Ticket routed to {target_queue.name}. "
                    f"Matched rule: "
                    f"{matched_rule.name if matched_rule else 'Fallback'}"
                )
            )

            db.add(routing_event)

            db.commit()
            db.refresh(ticket)

            logger.info(
                "Ticket %s classified successfully",
                ticket.ticket_number
            )

            # IMPORTANT: Exit the function after success
            return ticket

        except Exception as exc:
            db.rollback()

            ticket = db.query(Ticket).filter(
                Ticket.id == ticket.id
            ).first()

            logger.exception(
                "Classification attempt %s failed for ticket %s",
                attempt,
                ticket.ticket_number
            )

            ticket.classification_error = str(exc)
            db.commit()

            if not is_retryable_error(exc):
                break

            if attempt == MAX_ATTEMPTS:
                break

            delay = get_retry_delay(exc, attempt)

            logger.warning(
                "Retrying classification for ticket %s after %s seconds",
                ticket.ticket_number,
                delay
            )

            await asyncio.sleep(delay)


    # 9. All classification attempts failed
    ticket.classification_status = "failed"
    ticket.queue_id = triage_queue.id
    

    db.commit()
    db.refresh(ticket)

    logger.error(
        "Classification failed for ticket %s. Assigned to Triage.",
        ticket.ticket_number
    )

    return ticket

@router.post("/import-email")
@limiter.limit("5/minute")
async def import_email_ticket(
    request: Request,
    data: EmailTicketImport,
    db: Session = Depends(get_db)
):
    logger.info("Importing email-style ticket")
    ticket_data = TicketCreate(
        customer_name=data.customer_name,
        customer_email=data.customer_email,
        message=f"Subject: {data.subject}\n\n{data.body}"
    )

    return await create_ticket(
        request=request,
        data=ticket_data,
        db=db
    )


@router.patch("/{ticket_id}/review")
def review_ticket(
    ticket_id: int,
    data: TicketReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only agents and admins can review tickets"
        )

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    if ticket.classification_status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Ticket classification is not completed"
        )

    try:
        # Find an existing feedback record.
        # Update it instead of creating duplicate reviews.
        feedback = db.query(ClassificationFeedback).filter(
            ClassificationFeedback.ticket_id == ticket.id
        ).first()

        if feedback is None:
            feedback = ClassificationFeedback(
                ticket_id=ticket.id,
                predicted_language=ticket.predicted_language,
                predicted_script=ticket.predicted_script,
                predicted_category=ticket.predicted_category,
                predicted_urgency=ticket.predicted_urgency,
                predicted_queue_id=ticket.predicted_queue_id,
                corrected_by=current_user.id
            )
            db.add(feedback)

        feedback.corrected_by = current_user.id

        # ACTION 1: Agent confirms the AI prediction
        if data.action == "confirm":
            feedback.review_status = "confirmed"

            feedback.corrected_language = None
            feedback.corrected_script = None
            feedback.corrected_category = None
            feedback.corrected_urgency = None
            feedback.corrected_queue_id = None

            event_type = "CLASSIFICATION_CONFIRMED"

            details = (
                f"Agent {current_user.name} confirmed "
                "the AI classification and routing."
            )

        # ACTION 2: Agent corrects the AI prediction
        else:
            corrections = data.model_dump(
                exclude={"action"},
                exclude_unset=True
            )

            # Ensure at least one correction is provided.
            if not any(
                value is not None for value in corrections.values()
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Please provide at least one correction"
                )

            old_queue_id = ticket.queue_id

            # Check whether the category is actually changing.
            category_changed = (
                data.corrected_category is not None
                and data.corrected_category != ticket.category
            )

            # Update classification fields.
            if data.corrected_language is not None:
                ticket.language = data.corrected_language

            if data.corrected_script is not None:
                ticket.script = data.corrected_script

            if data.corrected_category is not None:
                ticket.category = data.corrected_category

            if data.corrected_urgency is not None:
                ticket.urgency = data.corrected_urgency

            # ROUTING CASE 1:
            # Agent explicitly selects a queue.
            if data.corrected_queue_id is not None:

                target_queue = db.query(Queue).filter(
                    Queue.id == data.corrected_queue_id
                ).first()

                if not target_queue:
                    raise HTTPException(
                        status_code=404,
                        detail="Corrected queue not found"
                    )

                routing_method = "Agent selected queue"

            # ROUTING CASE 2:
            # Category actually changed.
            # Re-evaluate automatic routing rules.
            elif category_changed:

                classification = {
                    "language": ticket.language,
                    "script": ticket.script,
                    "category": ticket.category,
                    "urgency": ticket.urgency,
                    "confidence": ticket.confidence
                }

                routing_result = route_ticket(
                    db,
                    classification
                )

                target_queue = routing_result["queue"]

                if target_queue is None:
                    raise HTTPException(
                        status_code=400,
                        detail="No suitable queue found for this ticket"
                    )

                if data.corrected_urgency is None:
                    ticket.urgency = routing_result["urgency"]

                routing_method = "Automatic routing rules"

            # ROUTING CASE 3:
            # No category change and no manual queue selection.
            # Preserve the existing queue.
            else:

                target_queue = db.query(Queue).filter(
                    Queue.id == ticket.queue_id
                ).first()

                if not target_queue:
                    raise HTTPException(
                        status_code=404,
                        detail="Existing ticket queue not found"
                    )

                routing_method = "Existing queue preserved"

            # Assign the final queue.
            ticket.queue_id = target_queue.id

            feedback.review_status = "corrected"

            feedback.corrected_language = data.corrected_language
            feedback.corrected_script = data.corrected_script
            feedback.corrected_category = data.corrected_category
            feedback.corrected_urgency = data.corrected_urgency

            # Store the final queue selected by the agent
            # or determined by routing rules.
            feedback.corrected_queue_id = target_queue.id

            event_type = (
                "REROUTED"
                if old_queue_id != target_queue.id
                else "CLASSIFICATION_CORRECTED"
            )

            details = (
                f"Agent {current_user.name} corrected "
                f"the classification. "
                f"Previous queue: {old_queue_id}. "
                f"New queue: {target_queue.id}. "
                f"Corrections: {corrections}. "
                f"Routing method: {routing_method}."
            )

        event = TicketEvent(
            ticket_id=ticket.id,
            actor_id=current_user.id,
            event_type=event_type,
            details=details
        )

        db.add(event)
        db.commit()

        db.refresh(ticket)
        db.refresh(feedback)

        logger.info(
            "Ticket review saved: ticket_id=%s action=%s review_status=%s queue_id=%s actor_id=%s",
            ticket.id,
            data.action,
            feedback.review_status,
            ticket.queue_id,
            current_user.id,
        )

        return {
            "message": "Ticket review saved successfully",
            "ticket_id": ticket.id,
            "review_status": feedback.review_status,
            "current_queue_id": ticket.queue_id,
            "feedback_id": feedback.id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception("Ticket review failed")

        raise HTTPException(
            status_code=500,
            detail="Could not save ticket review"
        )

        
        

@router.get("/", response_model=list[TicketListResponse])
def get_tickets(
    queue_id: int | None = Query(default=None, gt=0),
    ticket_status: str | None = Query(default=None),
    classification_status: str | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Only agents and admins can view the workspace.
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    query = db.query(Ticket).options(
        joinedload(Ticket.queue)
    )

    # Filter tickets by queue.
    if queue_id is not None:
        query = query.filter(
            Ticket.queue_id == queue_id
        )

    # Filter tickets by ticket status.
    if ticket_status is not None:
        allowed_statuses = [
            "open",
            "in_progress",
            "resolved",
            "closed"
        ]

        if ticket_status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid ticket status"
            )

        query = query.filter(
            Ticket.status == ticket_status
        )

    # Filter tickets by classification status.
    if classification_status is not None:
        allowed_classification_statuses = [
            "pending",
            "completed",
            "failed"
        ]

        if classification_status not in allowed_classification_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid classification status"
            )

        query = query.filter(
            Ticket.classification_status == classification_status
        )

    tickets = (
        query
        .order_by(Ticket.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return tickets



@router.get("/{ticket_id}", response_model=TicketDetailResponse)
def get_ticket_details(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    ticket = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.queue),
            selectinload(Ticket.messages)
        )
        .filter(Ticket.id == ticket_id)
        .first()
    )

    if not ticket:
        logger.warning("Ticket retrieval failed: ticket_id=%s not found", ticket_id)
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    ticket.first_response_sla_status = get_sla_status(
        ticket.first_response_due_at,
        ticket.first_response_at
    )

    ticket.resolution_sla_status = get_sla_status(
        ticket.resolution_due_at,
        ticket.resolved_at
    )
    ticket.first_response_remaining_seconds = (
        None
        if ticket.first_response_at is not None
        else get_remaining_sla_time(ticket.first_response_due_at)
    )

    ticket.resolution_remaining_seconds = (
        None
        if ticket.resolved_at is not None
        else get_remaining_sla_time(ticket.resolution_due_at)
    )

    return ticket

@router.patch("/{ticket_id}/manual-classification")
def manual_classify_ticket(
    ticket_id: int,
    data: ManualClassification,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Only agents and admins can manually classify tickets.
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only agents and admins can classify tickets"
        )

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        logger.warning("Manual classification failed: ticket_id=%s not found", ticket_id)
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    # Manual classification is only allowed when AI
    # classification is pending or failed.
    if ticket.classification_status not in ["pending", "failed"]:
        raise HTTPException(
            status_code=400,
            detail="Manual classification is only allowed for pending or failed tickets"
        )

    try:
        # CASE 1: Agent manually selects a queue.
        if data.queue_id is not None:

            target_queue = db.query(Queue).filter(
                Queue.id == data.queue_id
            ).first()

            if not target_queue:
                raise HTTPException(
                    status_code=404,
                    detail="Selected queue not found"
                )

            routing_method = "Agent selected queue"

        # CASE 2: Agent doesn't select a queue.
        # Use automatic routing rules.
        else:

            classification = {
                "language": data.language,
                "script": data.script,
                "category": data.category,
                "urgency": data.urgency,
                "confidence": None
            }

            routing_result = route_ticket(
                db,
                classification
            )

            target_queue = routing_result["queue"]

            if target_queue is None:
                raise HTTPException(
                    status_code=400,
                    detail="No suitable queue found"
                )

            routing_method = "Automatic routing rules"

        # Save manually classified values.
        ticket.language = data.language
        ticket.script = data.script
        ticket.category = data.category
        ticket.urgency = data.urgency

        ticket.queue_id = target_queue.id

        # Mark classification as completed.
        ticket.classification_status = "completed"

        # Clear previous AI classification error.
        ticket.classification_error = None

        # Record the manual classification event.
        event = TicketEvent(
            ticket_id=ticket.id,
            actor_id=current_user.id,
            event_type="MANUALLY_CLASSIFIED",
            details=(
                f"Ticket manually classified by "
                f"{current_user.name}. "
                f"Language: {data.language}. "
                f"Script: {data.script}. "
                f"Category: {data.category}. "
                f"Urgency: {data.urgency}. "
                f"Queue: {target_queue.id}. "
                f"Routing method: {routing_method}."
            )
        )

        db.add(event)

        db.commit()
        db.refresh(ticket)

        logger.info(
            "Ticket manually classified: ticket_id=%s category=%s urgency=%s queue_id=%s routing_method=%s actor_id=%s",
            ticket.id,
            ticket.category,
            ticket.urgency,
            ticket.queue_id,
            routing_method,
            current_user.id,
        )

        return {
            "message": "Ticket manually classified successfully",
            "ticket_id": ticket.id,
            "classification_status": ticket.classification_status,
            "language": ticket.language,
            "script": ticket.script,
            "category": ticket.category,
            "urgency": ticket.urgency,
            "queue_id": ticket.queue_id,
            "routing_method": routing_method
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception("Manual ticket classification failed")

        raise HTTPException(
            status_code=500,
            detail="Could not manually classify ticket"
        )