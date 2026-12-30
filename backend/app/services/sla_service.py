from datetime import datetime, timedelta, timezone
import logging

logger = logging.getLogger(__name__)


# SLA targets in hours
FIRST_RESPONSE_SLA_HOURS = 4
RESOLUTION_SLA_HOURS = 24


def calculate_sla_deadlines(created_at: datetime):
    """
    Calculate first response and resolution deadlines.
    """
    try:
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)

        first_response_due_at = created_at + timedelta(
            hours=FIRST_RESPONSE_SLA_HOURS
        )

        resolution_due_at = created_at + timedelta(
            hours=RESOLUTION_SLA_HOURS
        )

        return first_response_due_at, resolution_due_at
    except Exception:
        logger.exception("Failed to calculate SLA deadlines")
        raise


def get_sla_status(due_at, completed_at=None):
    """
    Determine whether an SLA is met, pending, or breached.
    """

    if due_at is None:
        return "not_started"

    if completed_at is not None:
        if completed_at.tzinfo is None:
            completed_at = completed_at.replace(tzinfo=timezone.utc)

        if due_at.tzinfo is None:
            due_at = due_at.replace(tzinfo=timezone.utc)

        status = "met" if completed_at <= due_at else "breached"
        logger.debug("SLA status evaluated (completed): status=%s", status)
        return status

    if due_at.tzinfo is None:
        due_at = due_at.replace(tzinfo=timezone.utc)

    current_time = datetime.now(timezone.utc)

    if current_time > due_at:
        logger.debug("SLA status evaluated (active): status=breached")
        return "breached"

    logger.debug("SLA status evaluated (active): status=on_track")
    return "on_track"


def get_remaining_sla_time(due_at):
    if due_at is None:
        return None

    if due_at.tzinfo is None:
        due_at = due_at.replace(tzinfo=timezone.utc)

    remaining = due_at - datetime.now(timezone.utc)

    return max(0, int(remaining.total_seconds()))