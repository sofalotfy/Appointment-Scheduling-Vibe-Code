import sqlite3
from datetime import date, datetime, timedelta

SLOT_START_HOUR = 9
SLOT_END_HOUR = 17
SLOT_MINUTES = 60
BOOKING_WINDOW_DAYS = 14


class DomainError(Exception):
    pass


class ValidationError(DomainError):
    pass


class SlotTakenError(DomainError):
    pass


class NoAppointmentError(DomainError):
    pass


class RescheduleConfirmationRequired(DomainError):
    def __init__(self, existing):
        super().__init__(
            "A booking already exists for this name; confirm rescheduling"
        )
        self.existing = existing


def normalize_name(name):
    return name.strip().lower()


def _slot_times():
    times = []
    for hour in range(SLOT_START_HOUR, SLOT_END_HOUR):
        times.append(f"{hour:02d}:00")
    return times


def _window_dates(today=None):
    today = today or date.today()
    return [today + timedelta(days=offset) for offset in range(1, BOOKING_WINDOW_DAYS + 1)]


def _validate_window(date_str, today=None):
    parsed = date.fromisoformat(date_str)
    if parsed not in _window_dates(today):
        raise ValidationError("date is outside the booking window")


def _validate_slot(date_str, time_str, today=None):
    _validate_window(date_str, today)
    if time_str not in _slot_times():
        raise ValidationError("time is not in the slot grid")


def list_available_days(db, today=None):
    result = []
    for day in _window_dates(today):
        slots = available_slots(db, day.isoformat(), today=today)
        if slots:
            result.append({"date": day.isoformat(), "available_slots": len(slots)})
    return result


def available_slots(db, date_str, today=None):
    _validate_window(date_str, today)
    taken = {
        row["time"]
        for row in db.execute(
            "SELECT time FROM appointment WHERE date = ?", (date_str,)
        )
    }
    return [slot for slot in _slot_times() if slot not in taken]


def find_by_name(db, name):
    normalized = normalize_name(name)
    row = db.execute(
        "SELECT user_name, date, time FROM appointment WHERE user_name = ?",
        (normalized,),
    ).fetchone()
    if row is None:
        return None
    return {"name": row["user_name"], "date": row["date"], "time": row["time"]}


def book(db, name, date_str, time_str, now=None):
    normalized = normalize_name(name)
    _validate_slot(date_str, time_str)
    existing = find_by_name(db, normalized)
    if existing:
        raise RescheduleConfirmationRequired(existing)
    now = now or datetime.now().isoformat()
    try:
        db.execute(
            "INSERT INTO appointment (user_name, date, time, created_at, updated_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (normalized, date_str, time_str, now, now),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        db.rollback()
        if find_by_name(db, normalized):
            raise RescheduleConfirmationRequired(find_by_name(db, normalized)) from exc
        raise SlotTakenError("That time slot is already taken") from exc
    return {"name": normalized, "date": date_str, "time": time_str}


def reschedule(db, name, date_str, time_str, now=None):
    normalized = normalize_name(name)
    _validate_slot(date_str, time_str)
    existing = find_by_name(db, normalized)
    if not existing:
        raise NoAppointmentError("No active appointment found for this name")
    now = now or datetime.now().isoformat()
    try:
        db.execute(
            "UPDATE appointment SET date = ?, time = ?, updated_at = ?"
            " WHERE user_name = ?",
            (date_str, time_str, now, normalized),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        db.rollback()
        raise SlotTakenError("That time slot is already taken") from exc
    return {"name": normalized, "date": date_str, "time": time_str}


def cancel(db, name):
    normalized = normalize_name(name)
    cursor = db.execute("DELETE FROM appointment WHERE user_name = ?", (normalized,))
    db.commit()
    if cursor.rowcount == 0:
        raise NoAppointmentError("No active appointment found for this name")
    return {"message": "Appointment cancelled"}


def check(db, name):
    appointment = find_by_name(db, name)
    if appointment is None:
        raise NoAppointmentError("No appointment found for this name")
    return appointment