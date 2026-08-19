# Quickstart: Appointment Booking System

Validation guide for the feature. Implementation details live in `tasks.md` and the implementation phase.

## Prerequisites

- Python 3.14 virtual environment at `.venv` (created with uv).
- Dependencies: `fastapi`, `uvicorn`, `pytest`, `httpx` (for tests). Install with:

```sh
.venv/bin/uv pip install fastapi uvicorn pytest httpx
```

## Run the server

```sh
.venv/bin/uvicorn app.main:app --reload
```

Open <http://localhost:8000> in a browser. The booking page lets a user list days, pick a slot, and enter their name to book, reschedule, cancel, or check an appointment.

## Validation scenarios

Run each against a fresh database. See [data-model.md](data-model.md) for the data rules and [contracts/api.md](contracts/api.md) for exact request/response shapes.

1. **List available days** — `curl http://localhost:8000/api/days`
   Expected: JSON array of the next 14 days starting tomorrow, each with an `available_slots` count of 8.

2. **List slots for a day** — `curl http://localhost:8000/api/days/2026-08-20/slots`
   Expected: 8 slots `["09:00","10:00",...,"16:00"]`.

3. **Book an appointment** —
   `curl -X POST http://localhost:8000/api/book -H 'Content-Type: application/json' -d '{"name":"Alice","date":"2026-08-20","time":"09:00"}'`
   Expected: `201 Created` with message `"Appointment booked"`.

4. **Reschedule requires confirmation** — repeat the book call with the same name and a different slot.
   Expected: `409 Conflict` with `reschedule_required: true` and the existing appointment; the appointment is unchanged.

5. **Confirm reschedule** — after receiving the confirmation requirement, call `POST /api/reschedule` with the same name and the new slot.
   Expected: `200 OK` with message `"Appointment rescheduled"`.

6. **No double-booking** — book the same slot with a different name.
   Expected: `409 Conflict` with detail `"That time slot is already taken"`.

7. **Reschedule cannot overwrite another user** — with Alice at 2026-08-20 09:00 and Bob at 2026-08-20 10:00, reschedule Alice into 10:00.
   Expected: `409 Conflict` with detail `"That time slot is already taken"`; Alice's appointment is unchanged.

8. **Cancel** — `curl -X POST http://localhost:8000/api/cancel -H 'Content-Type: application/json' -d '{"name":"Alice"}'`
   Expected: `200 OK` with message `"Appointment cancelled"`. The following check must return `404`.

9. **Check appointment** — `curl http://localhost:8000/api/appointments/Alice`
   Expected: the appointment with name, date, and time. After cancellation, expected `404`.

10. **Validation** — book with an empty name, a date outside the window, or a time outside the slot grid.
    Expected: `422 Unprocessable Entity` for each.

## Verify

```sh
.venv/bin/python -m pytest tests/
```

Expected: all unit and integration tests pass.