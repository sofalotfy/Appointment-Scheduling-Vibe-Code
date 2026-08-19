# Implementation Plan: Appointment Booking System

**Branch**: `master` | **Date**: 2026-08-19 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/master/spec.md`

## Summary

Build a small browser-based appointment booking web service in Python. One service, one calendar, no accounts. Users book, reschedule, cancel, and check appointments identified by name. The system offers a fixed daily grid (09:00–17:00, 60-minute slots) for the next two weeks starting tomorrow. No double-booking is allowed, and each name holds at most one active appointment. Booking never silently overwrites an existing appointment: when the name already has one, the system asks the user to confirm, and only then performs a separate rescheduling operation. Data is stored in a SQLite database whose unique constraints enforce the no-double-booking rules at the database level.

## Technical Context

**Language/Version**: Python 3.14 (project virtualenv at `.venv`)

**Primary Dependencies**: FastAPI + uvicorn (web service), stdlib `sqlite3` (storage), pytest (testing); server-rendered HTML + minimal vanilla JS frontend

**Storage**: SQLite single-file database

**Testing**: pytest (unit tests for booking logic, integration tests for the HTTP API)

**Project Type**: web-service (single backend app serving pages and a JSON API)

**Performance Goals**: day/slot listing responses within 2 seconds (SC-001, SC-002)

**Constraints**: no accounts; one calendar; fixed schedule every day 09:00–17:00 (60-minute slots) for the next two weeks starting tomorrow; single active appointment per name; no double-booking; booking under an existing name returns a confirmation requirement instead of overwriting; rescheduling is a separate operation executed only after the user confirms and cannot overwrite another user's appointment

**Scale/Scope**: small single-service deployment at single-user concurrency

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Requirement | Status |
|------|-------------|--------|
| Python | Implement in Python (principle II) | PASS — Python 3.14 |
| Simplicity | No unnecessary abstractions (principle I) | PASS — single app, stdlib sqlite3, no frontend framework |
| Explicit Requirements | Decisions trace to spec; ambiguities resolved (principle III) | PASS — clarified via `/speckit.clarify`; remaining unknowns resolved in Phase 0 |
| Database | Use SQLite if a database is needed (principle IV) | PASS — SQLite |
| Testability | Components independently testable with automated tests (principle V) | PASS — pytest unit + integration suites |
| Verification | Verified via automated tests before completion (principle VI) | PASS — full test run is the completion gate |

All gates pass — no violations requiring justification.

## Project Structure

### Documentation (this feature)

```text
specs/master/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
app/
├── __init__.py
├── main.py              # FastAPI app: routes (pages + JSON API), startup schema init
├── db.py                # SQLite connection management, schema + unique constraints
├── models.py            # Pydantic models for requests/responses
├── services.py          # booking logic: days, slots, book, reschedule, cancel, check
└── static/
    └── app.js           # minimal vanilla JS calling the JSON API
templates/
└── index.html           # booking page (server-rendered)
tests/
├── unit/
│   └── test_services.py # schedule generation, book/reschedule/cancel/check logic
└── integration/
    └── test_api.py      # HTTP API behavior via FastAPI TestClient
```

**Structure Decision**: Single project — no separate frontend/backend split. The browser UI is served by the same app that exposes the JSON API, honoring the Simplicity principle and the small scope of the feature.

## Complexity Tracking

No constitution violations to justify — table omitted.