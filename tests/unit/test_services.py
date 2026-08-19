from datetime import date

import pytest

from app import services

TODAY = date(2026, 8, 19)
FIRST_DAY = "2026-08-20"
LAST_DAY = "2026-09-02"


def test_window_is_next_14_days_starting_tomorrow():
    dates = services._window_dates(TODAY)
    assert dates[0] == date(2026, 8, 20)
    assert dates[-1] == date(2026, 9, 2)
    assert len(dates) == 14


def test_slot_grid_is_eight_60_minute_slots():
    assert services._slot_times() == [
        "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00",
    ]


def test_available_days_lists_14_days_with_8_slots(db):
    days = services.list_available_days(db, today=TODAY)
    assert len(days) == 14
    assert days[0] == {"date": FIRST_DAY, "available_slots": 8}


def test_booked_slot_is_not_available(db):
    services.book(db, "Alice", FIRST_DAY, "09:00")
    slots = services.available_slots(db, FIRST_DAY, today=TODAY)
    assert "09:00" not in slots
    assert len(slots) == 7


def test_book_creates_appointment_and_normalizes_name(db):
    result = services.book(db, "  Alice  ", FIRST_DAY, "10:00")
    assert result["name"] == "alice"
    assert services.check(db, "ALICE")["time"] == "10:00"


def test_book_existing_name_raises_confirmation_without_change(db):
    services.book(db, "Alice", FIRST_DAY, "09:00")
    with pytest.raises(services.RescheduleConfirmationRequired) as exc_info:
        services.book(db, "Alice", "2026-08-21", "10:00")
    assert exc_info.value.existing["date"] == FIRST_DAY
    assert exc_info.value.existing["time"] == "09:00"
    assert services.check(db, "Alice")["time"] == "09:00"


def test_reschedule_updates_date_and_time(db):
    services.book(db, "Alice", FIRST_DAY, "09:00")
    result = services.reschedule(db, "Alice", "2026-08-21", "11:00")
    assert result == {"name": "alice", "date": "2026-08-21", "time": "11:00"}
    assert services.check(db, "Alice")["date"] == "2026-08-21"


def test_reschedule_to_taken_slot_raises(db):
    services.book(db, "Alice", FIRST_DAY, "09:00")
    services.book(db, "Bob", FIRST_DAY, "10:00")
    with pytest.raises(services.SlotTakenError):
        services.reschedule(db, "Alice", FIRST_DAY, "10:00")


def test_reschedule_unknown_name_raises(db):
    with pytest.raises(services.NoAppointmentError):
        services.reschedule(db, "Alice", FIRST_DAY, "09:00")


def test_cancel_removes_appointment_and_frees_slot(db):
    services.book(db, "Alice", FIRST_DAY, "09:00")
    services.cancel(db, "Alice")
    with pytest.raises(services.NoAppointmentError):
        services.check(db, "Alice")
    assert "09:00" in services.available_slots(db, FIRST_DAY, today=TODAY)


def test_cancel_unknown_name_raises(db):
    with pytest.raises(services.NoAppointmentError):
        services.cancel(db, "Alice")


def test_check_unknown_name_raises(db):
    with pytest.raises(services.NoAppointmentError):
        services.check(db, "Alice")


def test_out_of_window_date_raises_validation(db):
    with pytest.raises(services.ValidationError):
        services.available_slots(db, "2026-09-03", today=TODAY)
    with pytest.raises(services.ValidationError):
        services.book(db, "Alice", "2026-09-03", "09:00")


def test_invalid_slot_time_raises_validation(db):
    with pytest.raises(services.ValidationError):
        services.book(db, "Alice", FIRST_DAY, "18:00")
    with pytest.raises(services.ValidationError):
        services.book(db, "Alice", FIRST_DAY, "09:30")