# Feature Specification: Appointment Booking System

**Feature Branch**: `master`

**Created**: 2026-08-19

**Status**: Draft

**Input**: User description: "Build a small appointment booking system — one service, one calendar, no accounts. No double-booking."

## Clarifications

### Session 2026-08-19

- Q: How should users interact with the booking system? → A: Web application
- Q: Where should the appointment data be stored? → A: SQLite database (per constitution principle IV)
- Q: Which days and time slots should be bookable within the next two weeks? → A: Every day of the week, 09:00–17:00, 60-minute slots, starting tomorrow

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Book an Appointment (Priority: P1)
the user opens the booking page in a web browser and asks to book an appointment. the system will list him the available days of the next two weeks
the user will pick a day. the system will list him the available slots for that day
the user will pick the day slot. the system will ask him for name
the user will type his name. the system will check if a booking with that name already existsmassege
if so the system will ask the user if he want to reschedule the appointment to the new date and save the changes
else the system will save the appointment and send an informative massege

**Acceptance Scenarios**:

1. **Given** available booking slots in days exists, **When** user asks for available days, **Then** system return the available days
2. **Given** name has an active booking, **When** user tries too book an appointment with the same name, **Then** the user is asked if he want to reschedule that appointment
3. **Given** user name already has an active appointment **When** confirms to reschedule **Then** active appointment time and date should be changed to new user choice
4. **Given** user have booked or resheduled appointment **When** the system  saves the ne wappointment **Then** the user must be informed with an informative massege

### User Story 2 - Cancel Booking (Priority: P1)
the user opens the booking page in a web browser and asks to cancel an appointment. the system will ask for his name
teh user types his name. the system will check if an appointment already exists with that name
if yes the system will ask him to confirm
  the user will confirm the cancellation
  the system will cancel the appointment and send an informative massege
if no the system will inform the user that there is no appointment with that name

**Independent Test**: after calling cancel appointment action the canceled appointment must not be present in the database anymore

**Acceptance Scenarios**:

1. **Given** user has an active booking, **When** user cancels the appointment, **Then** the appointment should be canceled and removed from the database
2. **Given** user does not have an active booking, **When** user tries to cancel an appointment, **Then** the user should be informed that there is no active appointment with that name

### User Story 3 - Check Appointment (Priority: P1)
the user opens the booking page in a web browser and asks to check his appointment. the system will ask him for his name
the user types his name. the system return his name with appointment time and date

**Independent Test**: after calling the check booking action with the user name the action must return either the appointment if there is any or null if not

**Acceptance Scenarios**:

1. **Given** user has no appointment, **When** asks to check appointment, **Then** send an informative message
2. **Given** user has an appointment **When** asks to check appointment, **Then** return the appointment time and date



### Edge Cases

- What happens when a booking with the same name is already present?
- the user is asked if he wants to reshedule

- What happens when the user cancels while not having an appointment?
- the system informs him with an informative message

- what happens when there is no avaialable days in the next two weeks?
- the systems return an informative message that there is no available days in the next two weeks

- what happens when the user inputs an empty or whitespace name?
- the system asks him to type a value and repeats asking until he enters a valid value


## Requirements

### Functional Requirements

- **FR-001**: System MUST list available days in the next two weeks
- **FR-002**: System MUST list available slots for a given day
- **FR-003**: System MUST check if the user has an active booking
- **FR-004**: System MUST NOT allow more than one active appointment for the same date and time.
- **FR-005**: System MUST allow users to book an appointment
- **FR-006**: System MUST allow users to reschedule an appointment
- **FR-007**: System MUST allow users to cancel an appointment
- **FR-008**: System MUST provide a browser-based interface for booking, rescheduling, canceling, and checking appointments
- **FR-009**: System MUST offer the same daily schedule every day for the next two weeks starting tomorrow: 09:00–17:00, 60-minute slots, 8 bookable slots per day starting at 09:00 through 16:00, starting tomorrow



### Key Entities 

- **Appointment**: Represents a user's booking for a specific date and time.
- **Day**: Represents the service's available slots for a specific date.


### Data Model

- **Appointment**
  - id: Integer
  - user_name: String
  - date: Date
  - time: Time
  - created_at: DateTime
  - updated_at: DateTime

- **Day**
  - id: Integer
  - date: Date
  - available_slots: List<Time>
  - created_at: DateTime
  - updated_at: DateTime

  
## Success Criteria

the system can list available days in the next two weeks.
the system can list available slots in a day.
the system can check if a username already have an appointment.
the system can book an appointment.
the system can reschedule an appointment by changing the date and time.
the system can cancel an appointment.


### Measurable Outcomes

- **SC-001**: "System can list available days within 2 seconds"
- **SC-002**: "System can list available slots for a day within 2 seconds"
- **SC-003**: "No two active appointments can have the same date and time."
- **SC-004**: "Users can complete booking, rescheduling, canceling, and checking entirely through the web interface."

## Assumptions

- "Users have stable internet connectivity"
- "only one user will have the same name"
- "Day slots are fixed and do not change: every day of the week, 09:00–17:00, 60-minute slots, for the next two weeks starting tomorrow"
