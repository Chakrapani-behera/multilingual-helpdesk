from datetime import datetime, timedelta, timezone

from app.services.sla_service import (
    calculate_sla_deadlines,
    get_sla_status,
    get_remaining_sla_time,
)


# -------------------------------
# Tests for calculate_sla_deadlines
# -------------------------------

def test_calculate_sla_deadlines():
    created_at = datetime(2026, 12, 29, 10, 0, tzinfo=timezone.utc)

    first_response, resolution = calculate_sla_deadlines(created_at)

    assert first_response == created_at + timedelta(hours=4)
    assert resolution == created_at + timedelta(hours=24)


def test_calculate_deadlines_with_naive_datetime():
    created_at = datetime(2026, 12, 29, 10, 0)

    first_response, resolution = calculate_sla_deadlines(created_at)

    assert first_response.tzinfo == timezone.utc
    assert resolution.tzinfo == timezone.utc


# -------------------------------
# Tests for get_sla_status
# -------------------------------

def test_sla_status_not_started():
    assert get_sla_status(None) == "not_started"


def test_sla_status_met():
    due_at = datetime.now(timezone.utc) + timedelta(hours=2)
    completed_at = datetime.now(timezone.utc)

    assert get_sla_status(due_at, completed_at) == "met"


def test_sla_status_breached_after_completion():
    due_at = datetime.now(timezone.utc) - timedelta(hours=2)
    completed_at = datetime.now(timezone.utc)

    assert get_sla_status(due_at, completed_at) == "breached"


def test_sla_status_on_track():
    due_at = datetime.now(timezone.utc) + timedelta(hours=2)

    assert get_sla_status(due_at) == "on_track"


def test_sla_status_breached_without_completion():
    due_at = datetime.now(timezone.utc) - timedelta(hours=2)

    assert get_sla_status(due_at) == "breached"


def test_sla_status_exact_deadline_is_met():
    due_at = datetime.now(timezone.utc)

    assert get_sla_status(due_at, due_at) == "met"


def test_sla_status_with_naive_datetime():
    due_at = datetime.now(timezone.utc) + timedelta(hours=2)
    due_at = due_at.replace(tzinfo=None)

    assert get_sla_status(due_at) == "on_track"


# -------------------------------
# Tests for get_remaining_sla_time
# -------------------------------

def test_remaining_sla_time_for_none():
    assert get_remaining_sla_time(None) is None


def test_remaining_sla_time_for_future_deadline():
    due_at = datetime.now(timezone.utc) + timedelta(seconds=60)

    remaining = get_remaining_sla_time(due_at)

    assert 0 < remaining <= 60


def test_remaining_sla_time_for_expired_deadline():
    due_at = datetime.now(timezone.utc) - timedelta(hours=1)

    assert get_remaining_sla_time(due_at) == 0


def test_remaining_sla_time_with_naive_datetime():
    due_at = datetime.now(timezone.utc) + timedelta(seconds=60)
    due_at = due_at.replace(tzinfo=None)

    remaining = get_remaining_sla_time(due_at)

    assert 0 < remaining <= 60