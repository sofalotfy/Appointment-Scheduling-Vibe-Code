# HTTP API Contract

Base URL: `http://localhost:8000`

All endpoints return JSON. Errors use HTTP status codes with a `detail` message.

## Pages

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Booking UI (`templates/index.html`) |

## Endpoints

### GET `/api/days`

Returns the available days for the next two weeks starting tomorrow.

**200 OK**

```json
{
  "days": [
    { "date": "2026-08-20", "available_slots": 8 },
    { "date": "2026-08-21", "available_slots": 8 }
  ]
}
```

### GET `/api/days/{date}/slots`

Returns the available slots for a given date.

**200 OK**

```json
{
  "date": "2026-08-20",
  "slots": ["09:00", "10:00", "13:00"]
}
```

**404 Not Found** — date is outside the booking window.

```json
{ "detail": "Date is outside the booking window" }
```

### POST `/api/book`

Body: `{ "name": "string", "date": "YYYY-MM-DD", "time": "HH:MM" }`

Behavior:
- If the name has **no** active appointment, a new appointment is created (**201**).
- If the name **already has** an active appointment, the appointment is **not modified**. The system asks the user to confirm rescheduling and returns **409** with `reschedule_required: true` and the existing appointment.
- If the requested slot is already taken by a different name, returns **409** (no double-booking).

**201 Created** — new booking.

```json
{
  "message": "Appointment booked",
  "appointment": { "name": "alice", "date": "2026-08-20", "time": "09:00" }
}
```

**409 Conflict** — the name already has an active appointment; confirmation required.

```json
{
  "detail": "A booking already exists for this name; confirm rescheduling",
  "reschedule_required": true,
  "existing": { "name": "alice", "date": "2026-08-20", "time": "09:00" }
}
```

**409 Conflict** — the requested slot is already taken.

```json
{ "detail": "That time slot is already taken" }
```

**422 Unprocessable Entity** — invalid body (empty name, out-of-window date, invalid slot).

### POST `/api/reschedule`

Body: `{ "name": "string", "date": "YYYY-MM-DD", "time": "HH:MM" }`

Separate operation invoked **only after** the user confirms the reschedule.

Behavior:
- If the name has an active appointment, the appointment's date/time is updated to the new choice (**200**).
- If the name has no active appointment, returns **404**.
- If the target slot is already taken by a different name, returns **409** — the database-level `UNIQUE(date, time)` constraint prevents overwriting another user's appointment.

**200 OK** — rescheduled.

```json
{
  "message": "Appointment rescheduled",
  "appointment": { "name": "alice", "date": "2026-08-21", "time": "10:00" }
}
```

**404 Not Found** — no active appointment for the name.

```json
{ "detail": "No active appointment found for this name" }
```

**409 Conflict** — target slot already taken.

```json
{ "detail": "That time slot is already taken" }
```

**422 Unprocessable Entity** — invalid body.

### POST `/api/cancel`

Body: `{ "name": "string" }`

**200 OK**

```json
{ "message": "Appointment cancelled" }
```

**404 Not Found** — no active appointment for the name.

```json
{ "detail": "No active appointment found for this name" }
```

### GET `/api/appointments/{name}`

**200 OK**

```json
{
  "appointment": { "name": "alice", "date": "2026-08-20", "time": "09:00" }
}
```

**404 Not Found** — no appointment for the name.

```json
{ "detail": "No appointment found for this name" }
```

## Error summary

| Code | Meaning |
|------|---------|
| 200  | Success (read, cancel, reschedule) |
| 201  | Created (new booking) |
| 404  | Not found (date out of window, no appointment for name) |
| 409  | Slot already taken (double-booking) or reschedule confirmation required (existing name) |
| 422  | Validation failure |