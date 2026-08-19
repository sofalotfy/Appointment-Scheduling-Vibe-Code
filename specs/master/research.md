# Research: Appointment Booking System

Consolidated Phase 0 findings. Every decision records its rationale and the alternatives evaluated.

## Web Framework

- **Decision**: FastAPI (served by uvicorn)
- **Rationale**: minimal dependency footprint, automatic OpenAPI docs, built-in request validation via Pydantic, and a first-class TestClient for fast integration tests. Fits the Python + Simplicity constitution principles.
- **Alternatives considered**: Flask (simpler routing but manual validation and docs); Django (too heavy for a one-service tool); stdlib `http.server` (too low-level, poor testability).

## Frontend Approach

- **Decision**: server-rendered `index.html` page + small vanilla JS file that calls the JSON API
- **Rationale**: no build tooling or frontend framework; keeps the project simple and keeps all behavior testable at the API layer.
- **Alternatives considered**: React/Vue SPA (adds toolchain and complexity, violates Simplicity).

## Schedule & Timezone

- **Decision**: schedule is derived at runtime, not stored. Grid is every day for the next 14 days starting tomorrow, slots at 09:00, 10:00, ..., 16:00 (8 slots; last booking at 16:00 ends by 17:00). Times are naive server-local time.
- **Rationale**: fixed grid per FR-009 and the clarified assumption ("day slots are fixed and do not change"); single-service local deployment does not warrant timezone-aware handling.
- **Alternatives considered**: timezone-aware datetimes (overkill); storing `Day` rows (no benefit — the schedule is deterministic).

## Name Identity

- **Decision**: names are normalized (trim whitespace, case-insensitive) before use; a `UNIQUE` constraint on the normalized name enforces one active appointment per name.
- **Rationale**: the spec assumes "only one user will have the same name"; normalization prevents near-duplicate spellings from creating false new bookings. Booking under an existing name never overwrites: the API returns a confirmation-required response, and the update happens only through a separate reschedule operation after the user confirms.
- **Alternatives considered**: exact string matching (fragile); user accounts (explicitly out of scope).

## No-Double-Booking & Concurrency

- **Decision**: SQLite `UNIQUE` indexes on `(date, time)` and on normalized `user_name`; writes run inside transactions and integrity errors map to friendly `409` responses. The `UNIQUE(date, time)` constraint protects both inserts and reschedule updates, so moving an appointment into a slot held by another user fails at the database level and can never overwrite another user's appointment.
- **Rationale**: single-process deployment means SQLite constraints are sufficient to prevent double-booking with no lock manager or application-level race handling. Relying on the constraint (rather than check-then-write) guarantees the rule holds even for concurrent requests.
- **Alternatives considered**: check-then-insert in application code (race-prone); row/table locks (unnecessary at this scale).

## Cancellation Semantics

- **Decision**: cancel performs a hard delete of the appointment row.
- **Rationale**: the spec's acceptance scenarios and independent test state the canceled appointment "must not be present in the database anymore".
- **Alternatives considered**: soft delete with a `cancelled_at` flag (would break the hard-delete acceptance test and add state complexity).