# Data Model: Appointment Booking System

## Entities

### Appointment

| Field      | Type              | Constraints                                           |
|------------|-------------------|-------------------------------------------------------|
| id         | INTEGER           | Primary key, autoincrement                            |
| user_name  | TEXT              | NOT NULL; stored normalized (trimmed, lowercased); UNIQUE |
| date       | TEXT (ISO YYYY-MM-DD) | NOT NULL                                          |
| time       | TEXT (HH:MM, 24h) | NOT NULL                                              |
| created_at | TEXT (ISO datetime)  | NOT NULL                                          |
| updated_at | TEXT (ISO datetime)  | NOT NULL                                          |

### Uniqueness rules

- `UNIQUE(user_name)` — at most one active appointment per name. A booking for an existing name must never overwrite: the service routes such requests to a confirmation response instead of attempting an insert. The name frees up only when its row is deleted (cancel).
- `UNIQUE(date, time)` — no double-booking: one appointment per slot. This constraint protects both inserts and reschedule updates, so a reschedule cannot move an appointment into a slot held by another user.

## Derived: Day / Slots (not stored)

- Computed from the fixed schedule (FR-009): every day for the next 14 days starting tomorrow.
- Slots: 09:00, 10:00, ..., 16:00 (60-minute duration, 8 slots per day).
- A slot is **available** when no `Appointment` exists for that `(date, time)`.
- A day is **available** when at least one slot is free.

## State transitions

| Transition | Effect |
|------------|--------|
| book (new name)         | INSERT row |
| book (existing name)    | NO change — returns the existing appointment and asks the user to confirm rescheduling |
| reschedule (confirmed)  | UPDATE date, time, updated_at — separate operation, executed only after the user confirms |
| cancel                  | DELETE row (hard delete) |
| check                   | SELECT by user_name (no state change) |

## Validation rules

- `user_name`: non-empty after trim (spec edge case: empty/whitespace is rejected and re-prompted).
- `date`: must be within the next two weeks starting tomorrow.
- `time`: must be a member of the fixed slot grid.
- No double-booking: enforced by `UNIQUE(date, time)`.
- One active appointment per name: enforced by `UNIQUE(user_name)`.
- Rescheduling cannot overwrite another user's appointment: the `UNIQUE(date, time)` constraint applies to the UPDATE as well, so a move into an occupied slot fails and is reported as a conflict.