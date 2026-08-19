---

description: "Task list for the Appointment Booking System feature"

---

# Tasks: Appointment Booking System

**Input**: Design documents from `/specs/master/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Test tasks are included because the constitution mandates them — principle V (Testability: "Changes that introduce or modify behavior should include appropriate automated tests") and principle VI (Verification: "Verification should use automated tests or other appropriate objective checks").

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Single project layout per `plan.md`: `app/`, `templates/`, `tests/` at repository root
- Backend modules: `app/db.py`, `app/models.py`, `app/services.py`, `app/main.py`
- Frontend: `templates/index.html`, `app/static/app.js`
- Tests: `tests/unit/`, `tests/integration/`, `tests/contract/`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per plan.md (`app/`, `app/static/`, `templates/`, `tests/unit/`, `tests/integration/`, `tests/contract/`)
- [X] T002 Initialize Python project and install dependencies into `.venv` (`fastapi`, `uvicorn`, `pytest`, `httpx`) and record them in `pyproject.toml`
- [X] T003 [P] Configure pytest in `pyproject.toml` (test discovery for `tests/`, rootdir/path config)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 [P] Create `app/db.py`: SQLite connection helper and schema initialization creating the `Appointment` table with `UNIQUE(user_name)` and `UNIQUE(date, time)` constraints per `data-model.md`
- [X] T005 [P] Create `app/models.py`: Pydantic models `BookRequest`, `RescheduleRequest`, `CancelRequest`, `AppointmentResponse` per `contracts/api.md`
- [X] T006 [P] Create `tests/conftest.py`: pytest fixtures providing a fresh temporary SQLite database per test

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Book an Appointment (Priority: P1) 🎯 MVP

**Goal**: User opens the web page, lists available days and slots, books an appointment by name; when the name already has an appointment, the system asks for confirmation and only then performs a separate rescheduling operation.

**Independent Test**: Book a new appointment and verify it is stored; book again with the same name and verify a reschedule-confirmation response with no data change; confirm rescheduling and verify the appointment date/time changed.

### Tests for User Story 1 (write FIRST, ensure they FAIL before implementation)

- [X] T007 [P] [US1] Unit test schedule generation (next 14 days starting tomorrow, 09:00–16:00 60-minute slots) in `tests/unit/test_services.py`
- [X] T008 [P] [US1] Integration test `GET /api/days` and `GET /api/days/{date}/slots` (200 shape, 404 out-of-window) in `tests/integration/test_api.py`
- [X] T009 [P] [US1] Integration test `POST /api/book` (201 new booking, 409 `reschedule_required: true` for existing name, 409 slot taken) in `tests/integration/test_api.py`
- [X] T010 [P] [US1] Integration test `POST /api/reschedule` (200 rescheduled, 404 no appointment, 409 target slot taken by another user) in `tests/integration/test_api.py`

### Implementation for User Story 1

- [X] T011 [US1] Implement schedule generation (available days + available slots, derived not stored) in `app/services.py`
- [X] T012 [US1] Implement booking/reschedule service in `app/services.py`: normalize name (trim, lowercase), insert new appointment, detect existing name (return confirmation required, no change), reschedule update; rely on `UNIQUE` constraints and map `sqlite3.IntegrityError` to conflict
- [X] T013 [US1] Implement `GET /api/days` and `GET /api/days/{date}/slots` endpoints in `app/main.py`
- [X] T014 [US1] Implement `POST /api/book` endpoint in `app/main.py` (201 created / 409 reschedule confirmation / 409 slot taken / 422 validation)
- [X] T015 [US1] Implement `POST /api/reschedule` endpoint in `app/main.py` (200 rescheduled / 404 no appointment / 409 slot taken / 422 validation)
- [X] T016 [US1] Build booking UI in `templates/index.html` and `app/static/app.js`: list days, list slots, booking form, and reschedule confirmation prompt before calling `POST /api/reschedule`

**Checkpoint**: User Story 1 is fully functional and testable independently (MVP)

---

## Phase 4: User Story 2 - Cancel Booking (Priority: P1)

**Goal**: User enters their name and cancels their appointment; the appointment is removed from the database, and the user is informed.

**Independent Test**: Cancel an existing appointment and verify it is no longer present; cancel a name with no appointment and verify an informative response.

### Tests for User Story 2 (write FIRST, ensure they FAIL before implementation)

- [X] T017 [P] [US2] Integration test `POST /api/cancel` (200 cancelled + removed from DB, 404 no active appointment) in `tests/integration/test_api.py`

### Implementation for User Story 2

- [X] T018 [US2] Implement cancel service in `app/services.py`: normalize name, hard-delete appointment, 404 if none exists
- [X] T019 [US2] Implement `POST /api/cancel` endpoint in `app/main.py`
- [X] T020 [US2] Add cancel flow to the UI in `templates/index.html` and `app/static/app.js`

**Checkpoint**: User Stories 1 and 2 are independently functional

---

## Phase 5: User Story 3 - Check Appointment (Priority: P1)

**Goal**: User enters their name and the system returns their appointment date and time, or an informative message if none exists.

**Independent Test**: Check an existing appointment and verify date/time are returned; check a name with no appointment and verify an informative response.

### Tests for User Story 3 (write FIRST, ensure they FAIL before implementation)

- [X] T021 [P] [US3] Integration test `GET /api/appointments/{name}` (200 with appointment, 404 none) in `tests/integration/test_api.py`

### Implementation for User Story 3

- [X] T022 [US3] Implement check service in `app/services.py`: normalize name, return appointment or 404
- [X] T023 [US3] Implement `GET /api/appointments/{name}` endpoint in `app/main.py`
- [X] T024 [US3] Add check flow to the UI in `templates/index.html` and `app/static/app.js`

**Checkpoint**: All user stories are independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T025 Add validation and error handling across all endpoints (empty/whitespace name, out-of-window date, invalid slot → 422) in `app/models.py` and `app/main.py`
- [X] T026 Run all `quickstart.md` validation scenarios end-to-end and confirm expected outcomes
- [X] T027 Final verification: run full test suite (`pytest tests/`) and review implementation against spec acceptance scenarios and constitution Verification principle

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - Run sequentially in priority order (US1 → US2 → US3) because the stories share files (`app/services.py`, `app/main.py`, `templates/index.html`, `app/static/app.js`)
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - no dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational - reuses `app/services.py` and `app/main.py` built in US1, so it runs after US1
- **User Story 3 (P1)**: Can start after Foundational - reuses the same shared files, so it runs after US2

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Service logic before endpoints
- Endpoints before UI integration
- Story complete before moving to next priority

### Parallel Opportunities

- Setup tasks T002/T003 [P] can run in parallel after T001 creates the structure
- Foundational tasks T004/T005/T006 [P] can run in parallel
- All test tasks within a story are [P] and can run in parallel
- Within US1, T011 [P] (schedule generation) can run in parallel with T012 (booking service)
- No cross-story parallelism because the stories modify the same files

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Unit test schedule generation in tests/unit/test_services.py"
Task: "Integration test GET /api/days and /api/days/{date}/slots in tests/integration/test_api.py"
Task: "Integration test POST /api/book in tests/integration/test_api.py"
Task: "Integration test POST /api/reschedule in tests/integration/test_api.py"

# Launch backend modules together:
Task: "Implement schedule generation in app/services.py"
Task: "Create app/db.py with schema and unique constraints"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (book + reschedule confirmation)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (cancel) → Test independently → Deploy/Demo
4. Add User Story 3 (check) → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence